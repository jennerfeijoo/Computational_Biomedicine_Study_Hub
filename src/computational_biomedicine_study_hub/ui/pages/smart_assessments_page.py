"""Module-aware intelligent assessment UI.

Programming review is part of an assessment session and is shown only when the selected
modules contain explicit programming exercises.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import cast

from PySide6.QtCore import QRegularExpression, QSettings, Qt, Signal, Slot
from PySide6.QtGui import QFont, QSyntaxHighlighter, QTextCharFormat, QTextDocument
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPlainTextEdit,
    QPushButton,
    QRadioButton,
    QScrollArea,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from ...content.models import LearningModule
from ...i18n import AppLocale
from ...learning.ai_study_service import CodeFeedback
from ...learning.module_catalog import modules_for_course
from ...learning.smart_assessment_service import SmartAssessmentService, programming_exercises
from ...storage.ai_learning_store import AILearningStore, GeneratedQuestion
from .ai_study_pages import StudyPage, _AsyncResult


class PythonHighlighter(QSyntaxHighlighter):
    """Small dependency-free syntax highlighter for Python-like student code."""

    def __init__(self, document: QTextDocument) -> None:
        super().__init__(document)
        keyword = QTextCharFormat()
        keyword.setFontWeight(QFont.Weight.Bold)
        self._rules = [
            (QRegularExpression(rf"\b{word}\b"), keyword)
            for word in (
                "and or not if else elif for while in def return class import from as "
                "try except finally with lambda yield True False None"
            ).split()
        ]

    def highlightBlock(self, text: str) -> None:  # noqa: N802
        for pattern, fmt in self._rules:
            match = pattern.match(text)
            while match.hasMatch():
                self.setFormat(match.capturedStart(), match.capturedLength(), fmt)
                match = pattern.match(text, match.capturedEnd())


@dataclass(frozen=True, slots=True)
class _AssessmentState:
    questions: tuple[GeneratedQuestion, ...] = ()
    index: int = 0


class SmartAssessmentsPage(StudyPage):
    """Run mixed module assessments and optional module-specific code review."""

    bank_answered = Signal(str)

    @staticmethod
    def tab_title(locale: AppLocale) -> str:
        return {
            AppLocale.SPANISH_SPAIN: "Práctica mixta",
            AppLocale.ENGLISH: "Mixed practice",
            AppLocale.DANISH_DENMARK: "Blandet øvelse",
        }[locale]

    def persist(self) -> None:
        self._save_session()
        self._settings.setValue("mixed/course", self._course.currentText())
        self._settings.setValue("mixed/modules", [m.module_id for m in self._selected_modules()])

    def __init__(
        self,
        store: AILearningStore,
        locale: AppLocale,
        settings: QSettings | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(store, locale, settings, parent)
        self.setObjectName("mixedPracticePage")
        self._service = SmartAssessmentService(store)
        self._answered = False
        self._score = 0
        self._pending_answer = ""
        self._draft_key = ""
        self._state = _AssessmentState()
        self._modules: tuple[LearningModule, ...] = ()
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        root.addWidget(self._scroll)
        body = QWidget()
        body.setObjectName("mixedBody")
        self._scroll.setWidget(body)
        layout = QVBoxLayout(body)
        course_row = QHBoxLayout()
        self._course = QComboBox()
        self._course.addItems(["DM857", "DM847", "BMB830", "BMB831"])
        self._course.currentTextChanged.connect(self._refresh_module_list)
        course_row.addWidget(QLabel(self._text("Asignatura", "Course", "Kursus")))
        course_row.addWidget(self._course, 1)
        layout.addLayout(course_row)

        self._module_list = QListWidget()
        self._module_list.setSelectionMode(QListWidget.SelectionMode.NoSelection)
        hint = QLabel(
            self._text(
                "Elige uno o varios módulos. Practica con el banco del curso sin conexión o genera preguntas con Ollama.",
                "Choose one or more modules. Use the offline question bank or generate questions with Ollama.",
                "Vælg et eller flere moduler. Brug opgavebanken offline eller opret spørgsmål med Ollama.",
            )
        )
        hint.setWordWrap(True)
        layout.addWidget(hint)
        self._module_list.setObjectName("mixedModuleList")
        self._module_list.setWordWrap(True)
        self._module_list.setMinimumHeight(124)
        self._module_list.setMaximumHeight(160)
        layout.addWidget(self._module_list)

        self._start = QPushButton(
            self._text("Practicar sin conexión", "Practise offline", "Øv offline")
        )
        self._start.clicked.connect(lambda: self._start_assessment(False))
        self._start.setObjectName("mixedStart")
        self._start.setProperty("buttonRole", "primary")
        self._ai = QPushButton(
            self._text("Generar con Ollama", "Generate with Ollama", "Opret med Ollama")
        )
        self._ai.setProperty("buttonRole", "secondary")
        self._ai.clicked.connect(lambda: self._start_assessment(True))
        buttons = QHBoxLayout()
        buttons.addWidget(self._start, 1)
        buttons.addWidget(self._ai)
        layout.addLayout(buttons)

        self._question = QLabel()
        self._question.setTextFormat(Qt.TextFormat.PlainText)
        self._question.setObjectName("mixedPrompt")
        self._question.setWordWrap(True)
        self._answer_area = QWidget()
        self._answer_layout = QVBoxLayout(self._answer_area)
        self._feedback = QLabel()
        self._feedback.setTextFormat(Qt.TextFormat.PlainText)
        self._feedback.setWordWrap(True)
        self._submit = QPushButton(self._text("Responder", "Submit", "Svar"))
        self._submit.setProperty("buttonRole", "primary")
        self._submit.clicked.connect(self._advance)
        self._submit.setEnabled(False)
        layout.addWidget(self._question)
        layout.addWidget(self._answer_area)
        layout.addWidget(self._submit)
        layout.addWidget(self._feedback)

        self._code_title = QLabel(
            self._text(
                "Parte práctica de programación",
                "Programming component",
                "Programmeringsdel",
            )
        )
        self._code_title.setVisible(False)
        layout.addWidget(self._code_title)
        self._code_module = QComboBox()
        self._code_module.setVisible(False)
        self._code_module.currentIndexChanged.connect(self._refresh_code_exercises)
        layout.addWidget(self._code_module)
        self._code_exercise = QComboBox()
        self._code_exercise.setVisible(False)
        self._code_exercise.currentIndexChanged.connect(self._show_code_exercise)
        layout.addWidget(self._code_exercise)
        self._code_prompt = QLabel()
        self._code_prompt.setTextFormat(Qt.TextFormat.PlainText)
        self._code_prompt.setWordWrap(True)
        self._code_prompt.setVisible(False)
        layout.addWidget(self._code_prompt)
        self._code_editor = QPlainTextEdit()
        self._code_editor.setFont(QFont("Consolas", 10))
        self._code_editor.setVisible(False)
        PythonHighlighter(self._code_editor.document())
        layout.addWidget(self._code_editor, 1)
        self._send_code = QPushButton(
            self._text("Analizar código con IA", "Review code with AI", "Analyser kode med AI")
        )
        self._send_code.setVisible(False)
        self._send_code.clicked.connect(self._review_code)
        layout.addWidget(self._send_code)
        self._code_feedback = QTextEdit()
        self._code_feedback.setReadOnly(True)
        self._code_feedback.setVisible(False)
        layout.addWidget(self._code_feedback, 1)

        self._code_editor.textChanged.connect(self._save_code)
        self._code_editor.setMinimumHeight(150)
        for combo in (self._code_module, self._code_exercise):
            combo.setSizeAdjustPolicy(
                QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
            )
        self._course.setCurrentText(str(self._settings.value("mixed/course", "DM857")))
        self._refresh_module_list(self._course.currentText())
        layout.addStretch(1)

    def _save_code(self) -> None:
        if self._draft_key:
            self._settings.setValue(self._draft_key, self._code_editor.toPlainText())

    def _refresh_module_list(self, course_code: str) -> None:
        self._save_session()
        self._state = _AssessmentState()
        self._clear_answer_area()
        self._question.clear()
        self._feedback.clear()
        self._submit.setEnabled(False)
        selected = cast(list[str], self._settings.value("mixed/modules", [], type=list))
        self._module_list.clear()
        for module in modules_for_course(course_code, self._locale):
            item = QListWidgetItem(module.title)
            item.setData(Qt.ItemDataRole.UserRole, module.module_id)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(
                Qt.CheckState.Checked if module.module_id in selected else Qt.CheckState.Unchecked
            )
            self._module_list.addItem(item)
        self._hide_code_component()
        self._restore_session(course_code)

    def _save_session(self) -> None:
        state = self._state
        if not state.questions or state.index >= len(state.questions):
            return
        course = state.questions[0].course_code
        self._settings.setValue(
            f"mixed/session/{course}",
            json.dumps(
                {
                    "ids": [q.question_id for q in state.questions],
                    "index": state.index,
                    "score": self._score,
                    "answered": self._answered,
                    "answer": self._current_answer(),
                    "feedback": self._feedback.text() if self._answered else "",
                },
                ensure_ascii=False,
            ),
        )

    def _restore_session(self, course: str) -> None:
        raw = self._settings.value(f"mixed/session/{course}", "")
        if not raw:
            return
        try:
            state = json.loads(str(raw))
            ids = state["ids"]
            if not isinstance(ids, list) or not all(isinstance(key, str) for key in ids):
                return
            questions = self._store.session_questions(ids, course)
            index = int(state["index"])
            score = int(state["score"])
            if not (0 <= index < len(questions) and 0 <= score <= index + 1):
                return
        except (ValueError, TypeError, KeyError):
            return
        selected = {q.module_id for q in questions}
        self._modules = tuple(
            m for m in modules_for_course(course, self._locale) if m.module_id in selected
        )
        if len(self._modules) != len(selected):
            return
        for i in range(self._module_list.count()):
            item = self._module_list.item(i)
            item.setCheckState(
                Qt.CheckState.Checked
                if item.data(Qt.ItemDataRole.UserRole) in selected
                else Qt.CheckState.Unchecked
            )
        self._state = _AssessmentState(questions, index)
        self._score = score
        self._refresh_code_component()
        self._render_question()
        answer = str(state.get("answer", ""))
        editor = self._answer_area.findChild(QTextEdit)
        if editor is not None:
            editor.setPlainText(answer)
        for option in self._answer_area.findChildren(QRadioButton):
            option.setChecked(option.property("answer") == answer)
        if state.get("answered") is True:
            self._show_result(str(state.get("feedback", "")))

    def _selected_modules(self) -> tuple[LearningModule, ...]:
        ids = {
            str(self._module_list.item(index).data(Qt.ItemDataRole.UserRole))
            for index in range(self._module_list.count())
            if self._module_list.item(index).checkState() == Qt.CheckState.Checked
        }
        return tuple(
            module
            for module in modules_for_course(self._course.currentText(), self._locale)
            if module.module_id in ids
        )

    def _busy(self, busy: bool) -> None:
        for widget in (
            self._start,
            self._ai,
            self._course,
            self._module_list,
            self._send_code,
            self._code_module,
            self._code_exercise,
            self._code_editor,
            self._answer_area,
        ):
            widget.setEnabled(not busy)
        self._submit.setEnabled(not busy and self._state.index < len(self._state.questions))

    def _start_assessment(self, use_ai: bool = False) -> None:
        modules = self._selected_modules()
        if not modules:
            self._feedback.setText(
                self._text(
                    "Selecciona al menos un módulo.",
                    "Select at least one module.",
                    "Vælg mindst ét modul.",
                )
            )
            return
        self.persist()
        if not use_ai:
            self._assessment_generated(
                _AsyncResult(self._service.practice_bank(modules, self._locale))
            )
            return
        self._busy(True)
        self._feedback.setText(
            self._text("Generando evaluación…", "Generating assessment…", "Genererer evaluering…")
        )
        self._run(lambda service: service.generate_assessment(modules), self._assessment_generated)

    @Slot(object)
    def _assessment_generated(self, result: _AsyncResult) -> None:
        self._busy(False)
        if result.error is not None:
            self._feedback.setText(
                self._text(
                    "Comprueba Ollama o practica sin conexión. ",
                    "Check Ollama or practise offline. ",
                    "Kontrollér Ollama eller øv offline. ",
                )
                + str(result.error)
            )
            return
        self._modules = self._selected_modules()
        questions = cast(tuple[GeneratedQuestion, ...], result.value)
        self._score = 0
        self._state = _AssessmentState(questions=questions, index=0)
        self._refresh_code_component()
        self._render_question()
        self._save_session()

    def _render_question(self) -> None:
        self._clear_answer_area()
        self._answered = False
        self._answer_area.setEnabled(True)
        self._feedback.clear()
        if not self._state.questions or self._state.index >= len(self._state.questions):
            self._question.setText(
                self._text(
                    "Evaluación completada.", "Assessment completed.", "Evaluering afsluttet."
                )
                + f"  {self._score} / {len(self._state.questions)}"
            )
            self._submit.setEnabled(False)
            self._settings.remove(f"mixed/session/{self._course.currentText()}")
            return
        question = self._state.questions[self._state.index]
        self._question.setText(
            f"{self._state.index + 1}/{len(self._state.questions)}\n\n{question.prompt}"
        )
        if question.question_type == "multiple_choice":
            for option in question.options:
                radio = QRadioButton(option.replace("&", "&&"))
                radio.setProperty("answer", option)
                radio.setToolTip(option)
                self._answer_layout.addWidget(radio)
        else:
            editor = QTextEdit()
            editor.setAcceptRichText(False)
            editor.setMinimumHeight(100)
            editor.setObjectName("shortReasoningAnswer")
            editor.setPlaceholderText(
                self._text(
                    "Explica tu razonamiento…",
                    "Explain your reasoning…",
                    "Forklar din begrundelse…",
                )
            )
            self._answer_layout.addWidget(editor)
        self._feedback.clear()
        self._submit.setEnabled(True)
        self._submit.setText(self._text("Responder", "Submit", "Svar"))

    def _current_answer(self) -> str:
        question = self._state.questions[self._state.index]
        if question.question_type == "multiple_choice":
            for index in range(self._answer_layout.count()):
                item = self._answer_layout.itemAt(index)
                widget = item.widget() if item else None
                if isinstance(widget, QRadioButton) and widget.isChecked():
                    return str(widget.property("answer"))
            return ""
        editor = self.findChild(QTextEdit, "shortReasoningAnswer")
        return editor.toPlainText().strip() if editor is not None else ""

    def _advance(self) -> None:
        if self._answered:
            self._state = _AssessmentState(self._state.questions, self._state.index + 1)
            self._render_question()
            self._save_session()
        else:
            self._submit_answer()

    def _submit_answer(self) -> None:
        if not self._state.questions:
            return
        answer = self._current_answer()
        if not answer:
            self._feedback.setText(
                self._text("Introduce una respuesta.", "Enter an answer.", "Indtast et svar.")
            )
            return
        question = self._state.questions[self._state.index]
        if question.question_type == "multiple_choice":
            correct, feedback = self._service.grade_multiple_choice(question, answer)
            self._finish_question(correct, feedback, answer)
            return
        self._pending_answer = answer
        self._busy(True)
        self._run(lambda service: service.grade_short_answer(question, answer), self._short_graded)

    @Slot(object)
    def _short_graded(self, result: _AsyncResult) -> None:
        self._busy(False)
        if result.error is not None:
            self._feedback.setText(str(result.error))
            return
        correct, feedback = cast(tuple[bool, str], result.value)
        self._finish_question(correct, feedback, self._pending_answer)

    def _finish_question(self, correct: bool, feedback: str, answer: str) -> None:
        question = self._state.questions[self._state.index]
        self._store.record_question_attempt(
            question_id=question.question_id,
            course_code=question.course_code,
            module_id=question.module_id,
            is_correct=correct,
            user_answer=answer,
            feedback=feedback,
        )
        if question.question_id.startswith("practice:"):
            self.bank_answered.emit(question.question_id.split(":", 2)[2])
        self._score += int(correct)
        self._show_result(("✓ " if correct else "✗ " + question.correct_answer + "\n") + feedback)
        self._save_session()

    def _show_result(self, feedback: str) -> None:
        self._answered = True
        self._answer_area.setEnabled(False)
        self._feedback.setText(feedback)
        self._submit.setText(self._text("Siguiente", "Next", "Næste"))

    def _refresh_code_component(self) -> None:
        eligible = tuple(module for module in self._modules if programming_exercises(module))
        if not eligible:
            self._hide_code_component()
            return
        self._code_module.blockSignals(True)
        self._code_module.clear()
        for module in eligible:
            self._code_module.addItem(module.title, module.module_id)
        self._code_module.blockSignals(False)
        self._show_code_component()
        self._refresh_code_exercises()

    def _refresh_code_exercises(self) -> None:
        self._code_exercise.blockSignals(True)
        self._code_exercise.clear()
        module_id = self._code_module.currentData()
        module = next((m for m in self._modules if m.module_id == module_id), None)
        if module is None:
            self._code_exercise.blockSignals(False)
            self._code_prompt.clear()
            return
        for exercise in programming_exercises(module):
            self._code_exercise.addItem(exercise.exercise_id, exercise.exercise_id)
        self._code_exercise.blockSignals(False)
        self._show_code_exercise()

    def _show_code_exercise(self) -> None:
        self._draft_key = ""
        self._code_feedback.clear()
        module_id = self._code_module.currentData()
        exercise_id = self._code_exercise.currentData()
        module = next((m for m in self._modules if m.module_id == module_id), None)
        if module is None or not exercise_id:
            self._code_prompt.clear()
            self._code_editor.clear()
            return
        exercise = next(
            (e for e in programming_exercises(module) if e.exercise_id == exercise_id), None
        )
        if exercise is None:
            return
        self._code_prompt.setText(exercise.prompt)
        self._draft_key = f"mixed/code/{module_id}/{exercise_id}"
        self._code_editor.setPlainText(
            str(self._settings.value(self._draft_key, exercise.starter_code))
        )

    def _review_code(self) -> None:
        module_id = self._code_module.currentData()
        exercise_id = self._code_exercise.currentData()
        module = next((m for m in self._modules if m.module_id == module_id), None)
        if module is None or not exercise_id:
            return
        exercise = next(
            (e for e in programming_exercises(module) if e.exercise_id == exercise_id), None
        )
        if exercise is None:
            return
        source = self._code_editor.toPlainText().strip()
        if not source:
            self._code_feedback.setPlainText(
                self._text(
                    "Escribe o modifica el código antes de enviarlo.",
                    "Write or modify the code before submitting.",
                    "Skriv eller rediger koden før indsendelse.",
                )
            )
            return
        self._busy(True)
        self._code_feedback.setPlainText(self._text("Analizando…", "Reviewing…", "Analyserer…"))
        self._run(
            lambda service: service.review_code(
                course_code=module.course_code,
                module=module,
                exercise_id=exercise.exercise_id,
                prompt=exercise.prompt,
                source_code=source,
            ),
            self._code_review_finished,
        )

    @Slot(object)
    def _code_review_finished(self, result: _AsyncResult) -> None:
        self._busy(False)
        self._answer_area.setEnabled(not self._answered)
        if result.error is not None:
            self._code_feedback.setPlainText(str(result.error))
            return
        feedback = cast(CodeFeedback, result.value)
        self._code_feedback.setPlainText(
            self._text("1. Corrección", "1. Correctness", "1. Korrekthed")
            + "\n"
            + feedback.correctness
            + "\n\n"
            + self._text("2. Complejidad", "2. Complexity", "2. Kompleksitet")
            + "\n"
            + feedback.complexity
            + "\n\n"
            + self._text("3. Buenas prácticas", "3. Good practice", "3. God praksis")
            + "\n"
            + feedback.best_practices
            + "\n\n"
            + self._text("4. Mejora", "4. Improvement", "4. Forbedring")
            + "\n"
            + feedback.improvement
        )

    def _show_code_component(self) -> None:
        for widget in (
            self._code_title,
            self._code_module,
            self._code_exercise,
            self._code_prompt,
            self._code_editor,
            self._send_code,
            self._code_feedback,
        ):
            widget.setVisible(True)

    def _hide_code_component(self) -> None:
        for widget in (
            self._code_title,
            self._code_module,
            self._code_exercise,
            self._code_prompt,
            self._code_editor,
            self._send_code,
            self._code_feedback,
        ):
            widget.setVisible(False)

    def _clear_answer_area(self) -> None:
        while self._answer_layout.count():
            item = self._answer_layout.takeAt(0)
            widget = item.widget() if item else None
            if widget is not None:
                widget.setParent(None)
                widget.deleteLater()


__all__ = ["SmartAssessmentsPage"]
