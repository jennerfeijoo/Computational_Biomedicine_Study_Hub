"""Regression coverage for the actual desktop entry point with on-disk databases."""

import json
from types import SimpleNamespace

import pytest
from PySide6.QtCore import QSettings, Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QPlainTextEdit,
    QPushButton,
    QRadioButton,
    QTabWidget,
    QTextBrowser,
)

from computational_biomedicine_study_hub.application import MainWindow
from computational_biomedicine_study_hub.content.bmb830.exam_2026 import EXAM_QUESTIONS
from computational_biomedicine_study_hub.i18n import AppLocale
from computational_biomedicine_study_hub.integrations.ollama_chat import OllamaChatClient
from computational_biomedicine_study_hub.learning.module_catalog import (
    modules_for_course,
    modules_for_locale,
    question_bank,
)
from computational_biomedicine_study_hub.learning.progress import ConfidenceLevel
from computational_biomedicine_study_hub.learning.smart_assessment_service import (
    SmartAssessmentService,
)
from computational_biomedicine_study_hub.storage import AILearningStore, SQLiteProgressStore
from computational_biomedicine_study_hub.ui.pages.ai_study_pages import FlashcardsPage
from computational_biomedicine_study_hub.ui.pages.assessments_page import AssessmentsPage
from computational_biomedicine_study_hub.ui.pages.glossary_page import GlossaryPage
from computational_biomedicine_study_hub.ui.widgets import ObjectiveAssessmentWidget


@pytest.fixture
def desktop(qtbot, tmp_path):
    with SQLiteProgressStore(tmp_path / "learning_progress.sqlite3") as db:
        windows = []

        def start():
            prefs = QSettings(str(tmp_path / "local.ini"), QSettings.Format.IniFormat)
            window = MainWindow(settings=prefs, progress_store=db)
            qtbot.addWidget(window)
            windows.append(window)
            return window

        yield start
        for window in windows:
            if window._ai_learning_store is not None:
                window.close()


def test_course_tabs_oral_guides_and_r_work_survive_reopening(desktop):
    window = desktop()
    window.findChild(QPushButton, "assessmentBMB830").click()
    hub = window._stack.currentWidget()
    assert isinstance(hub, AssessmentsPage)
    assert hub.current_assessment_id == "bmb830.oral"
    assert hub.findChild(QTabWidget, "assessmentCourseTabs").count() == 5
    oral = hub.bmb830_oral_page
    assert len(EXAM_QUESTIONS) == 12
    for q in EXAM_QUESTIONS:
        assert oral.select_prompt(f"bmb830.exam2026.q{q.number:02d}")
        assert oral.current_prompt.question == q.question
        assert oral._criteria.isHidden()
        oral._reveal.click()
        assert q.study_criteria[0] in oral._criteria.text()
    oral.transcript_editor.setPlainText("My PCA notes")
    oral._start_timer.click()
    assert oral._timer.isActive() and oral._criteria.isHidden()
    oral._start_timer.click()
    oral._modes.setCurrentIndex(1)
    selector = oral.findChild(QComboBox, "bmb830RExerciseSelector")
    draft = oral.findChild(QPlainTextEdit, "exerciseDraft")
    checked = oral.findChild(QCheckBox, "exerciseReviewed")
    solutions = oral.findChild(QCheckBox, "exerciseSolution")
    viewer = oral.findChild(QTextBrowser, "bmb830RExerciseReader")
    assert selector.count() == 47
    for i in range(47):
        selector.setCurrentIndex(i)
        assert f"Exercise {selector.currentData()}" in viewer.toPlainText()
        assert not solutions.isChecked()
        assert "Solution" not in viewer.toPlainText().splitlines()
        solutions.click()
        assert "Solution" in viewer.toPlainText()
        assert "CautionSolution" not in viewer.toPlainText()
    draft.setPlainText("limma workflow")
    checked.click()
    solutions.click()
    assert "eBayes" not in viewer.toPlainText().split("Checkpoint")[-1]
    selector.setCurrentIndex(0)
    assert not draft.toPlainText() and not checked.isChecked()
    assert solutions.isChecked()
    selector.setCurrentIndex(46)
    window.close()
    restored = desktop()._stack.currentWidget()
    assert restored.current_assessment_id == "bmb830.oral"
    page = restored.bmb830_oral_page
    assert page.transcript_editor.toPlainText() == "My PCA notes"
    assert page._modes.currentIndex() == 1
    assert page._exercises._selector.currentData() == "7.5"
    assert page._exercises._draft.toPlainText() == "limma workflow"
    assert page._exercises._reviewed.isChecked()
    assert not page._exercises._solution.isChecked()


def test_mixed_practice_grades_once_keeps_answers_and_restarts(desktop):
    window = desktop()
    window.navigate("assessments")
    hub = window._stack.currentWidget()
    assert hub.select_assessment("mixed")
    mixed = hub.page("mixed")
    mixed._course.setCurrentText("BMB830")
    mixed._module_list.item(0).setCheckState(Qt.CheckState.Checked)
    mixed._start.click()
    question = mixed._state.questions[0]
    for button in mixed.findChildren(QRadioButton):
        if button.property("answer") == question.correct_answer:
            button.click()
    mixed._submit.click()
    assert mixed._feedback.text().startswith("✓")
    assert mixed._score == 1
    mixed._start.click()
    mixed._submit.click()
    assert mixed._state.index == 0
    assert mixed._store.module_performance("BMB830")[question.module_id] == (1, 1)
    window.close()
    restored = desktop()
    assert restored._stack.currentWidget().current_assessment_id == "mixed"
    assert question.question_id.split(":", 2)[2] in restored._answered
    assert restored._ai_learning_store.module_performance("BMB830")[question.module_id] == (1, 1)


def test_course_resume_and_question_coverage(desktop):
    window = desktop()
    window.navigate("course/bmb831")
    course = window._stack.currentWidget()
    assert course.select_module(4)
    assert course.reader.select_section_index(4)
    widget = course.reader.findChild(ObjectiveAssessmentWidget)
    card = widget.question_cards[0]
    item = next(q for q in course.reader._objective_question_bank if q.item_id == card.item_id)
    card.choose_option(item.correct_option_ids[0])
    card.choose_confidence(ConfidenceLevel.MEDIUM)
    card.check_answer()
    assert card.item_id in window._answered
    window.close()
    restored = desktop()
    assert restored._stack.currentWidget().current_module_index == 4
    assert restored._stack.currentWidget().reader.current_section_index == 4
    assert card.item_id in restored._answered


def test_glossary_search_and_cards_without_a_model(desktop):
    window = desktop()
    window.navigate("glossary")
    glossary = window._stack.currentWidget()
    assert isinstance(glossary, GlossaryPage)
    glossary._search.setText("zzzzzzzz")
    assert not glossary._open.isEnabled()
    glossary._search.setText("BMB830 regresion")
    assert glossary._open.isEnabled()
    module, _ = glossary._matches[0]
    glossary._open.click()
    reader = window._stack.currentWidget().reader
    assert reader.module.module_id == module.module_id and reader.current_section_index == 1
    window.navigate("flashcards")
    cards = window._stack.currentWidget()
    assert isinstance(cards, FlashcardsPage)
    cards._next.click()
    front = cards._card.toPlainText()
    cards._reveal.click()
    assert cards._card.toPlainText() != front
    window.close()
    assert desktop()._stack.currentWidget()._card.toPlainText() == front


@pytest.mark.parametrize("locale", list(AppLocale))
def test_offline_bank_integrity_and_coverage(locale):
    modules = modules_for_locale(locale)
    assert len(modules) == 45
    questions = [q for m in modules for q in question_bank(m.module_id, m.course_code, locale)]
    assert len(questions) == len({q.item_id for q in questions}) == 940
    assert len({q.prompt for q in questions}) == len(questions)
    assert all(
        len(q.correct_answers) == 1 and q.options.count(q.correct_answers[0]) == 1
        for q in questions
    )
    with AILearningStore(":memory:") as store:
        service = SmartAssessmentService(store)
        selected = modules_for_course("DM857", locale)
        sample = service.practice_bank(selected, locale)
        assert {q.module_id for q in sample} == {m.module_id for m in selected}
        assert all(service.grade_multiple_choice(q, q.correct_answer)[0] for q in sample)


def test_background_generation_uses_saved_model_and_thread_local_storage(
    desktop, qtbot, monkeypatch
):
    def generate(self, messages, **kwargs):
        assert kwargs["model"] == "local-test"
        return SimpleNamespace(
            content=json.dumps({"cards": [{"front": "Question", "back": "Response"}]})
        )

    monkeypatch.setattr(OllamaChatClient, "chat", generate)
    window = desktop()
    window.navigate("flashcards")
    cards = window._stack.currentWidget()
    cards._settings.setValue("ollama/model", "local-test")
    cards._generate.click()
    qtbot.waitUntil(cards._generate.isEnabled, timeout=5000)
    assert cards._cards[-1][1:] == ("Question", "Response")
    window.close()
    assert desktop()._stack.currentWidget()._cards[-1][1:] == ("Question", "Response")


def test_switch_language_mid_session_does_not_duplicate_answers(desktop, qapp):
    window = desktop()
    window.navigate("assessments")
    hub = window._stack.currentWidget()
    hub.select_assessment("mixed")
    mixed = hub.page("mixed")
    mixed._module_list.item(0).setCheckState(Qt.CheckState.Checked)
    mixed._start.click()
    mixed.findChildren(QRadioButton)[0].click()
    mixed._submit.click()
    state = mixed._state
    score = mixed._score
    window._language.set_locale("en")
    qapp.processEvents()
    restored = window._stack.currentWidget().page("mixed")
    assert restored._state == state
    assert restored._score == score and restored._answered
    restored._submit.click()
    assert restored._state.index == 1
    assert restored._store.module_performance("DM857")[state.questions[0].module_id][0] == 1
    window.close()
    assert desktop()._stack.currentWidget().page("mixed")._state.index == 1


def test_a_malformed_model_answer_cannot_be_graded_as_correct(monkeypatch):
    module = modules_for_course("BMB830", AppLocale.ENGLISH)[0]
    with AILearningStore(":memory:") as store:
        service = SmartAssessmentService(store)
        item = {
            "type": "multiple_choice",
            "prompt": "Choose",
            "options": ["A", "B", "C", "D"],
            "correct_answer": "Z",
            "rationale": "reason",
        }
        assert service._validate_question(item, module, "now") is None
        item["correct_answer"] = "A"
        item["options"] = ["A", "A", "B", "C"]
        assert service._validate_question(item, module, "now") is None
        question = service.practice_bank((module,), AppLocale.ENGLISH)[0]
        monkeypatch.setattr(
            OllamaChatClient,
            "chat",
            lambda *a, **kw: SimpleNamespace(content='{"correct":"false","feedback":"review"}'),
        )
        with pytest.raises(ValueError):
            service.grade_short_answer(question, "test")
