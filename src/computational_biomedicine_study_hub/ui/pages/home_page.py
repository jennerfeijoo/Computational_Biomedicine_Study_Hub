"""Semester dashboard and course selection page."""

from __future__ import annotations

from collections.abc import Iterable

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from ...courses.models import CourseRegistration
from ...i18n import AppLocale, MessageKey, Translator
from ...learning.module_catalog import bank_ids
from ...learning.review_catalog import authored_objective_catalog


class CourseCard(QFrame):
    """Clickable localized summary card for one registered course."""

    selected = Signal(str)
    assessment = Signal(str)

    def __init__(
        self,
        course: CourseRegistration,
        translator: Translator,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("courseCard")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(8)

        code = QLabel(course.code)
        code.setObjectName("courseCardCode")
        line = QHBoxLayout()
        line.addWidget(code)
        line.addStretch()

        title = QLabel(course.title_for(translator.locale))
        title.setObjectName("courseCardTitle")
        title.setWordWrap(True)

        metadata = QLabel(
            translator.text(
                MessageKey.COURSE_METADATA,
                semester=course.semester,
                ects=course.ects,
            )
        )
        metadata.setObjectName("courseCardMetadata")
        line.addWidget(metadata)
        layout.addLayout(line)
        layout.addWidget(title)

        summary = QLabel(course.summary_for(translator.locale))
        summary.setObjectName("courseCardSummary")
        summary.setWordWrap(True)
        layout.addWidget(summary)
        layout.addStretch(1)

        self._bank_ids = bank_ids(course.code)
        self._progress = QProgressBar()
        self._progress.setObjectName("bankProgress")
        self._progress.setRange(0, len(self._bank_ids))
        self._progress.setTextVisible(False)
        self._counter = QLabel()
        self._counter.setObjectName("bankCount")
        self._label = {
            AppLocale.SPANISH_SPAIN: "Preguntas practicadas",
            AppLocale.ENGLISH: "Questions practised",
            AppLocale.DANISH_DENMARK: "Øvede spørgsmål",
        }[translator.locale]
        layout.addWidget(self._counter)
        layout.addWidget(self._progress)
        self._targets = {
            key for key in authored_objective_catalog(translator.locale) if key[0] == course.code
        }
        self._recall = QLabel()
        self._recall.setObjectName("spacedRecall")
        self._recall.setWordWrap(True)
        self._recall_text, hint = {
            AppLocale.SPANISH_SPAIN: (
                "Objetivos con aciertos espaciados",
                "Dos preguntas o retos distintos acertados sin pistas ni solución, con al menos 24 horas de separación. Es un dato histórico.",
            ),
            AppLocale.ENGLISH: (
                "Objectives with spaced recall",
                "Two different questions or challenges answered correctly without hints or solutions, at least 24 hours apart. Historical measure.",
            ),
            AppLocale.DANISH_DENMARK: (
                "Læringsmål med gentagen genkaldelse",
                "To forskellige spørgsmål eller opgaver besvaret korrekt uden hjælp eller løsning med mindst 24 timers mellemrum. Historisk mål.",
            ),
        }[translator.locale]
        self._recall.setToolTip(hint)
        self._recall.setAccessibleDescription(hint)
        layout.addWidget(self._recall)
        self.update_coverage(set())
        open_button = QPushButton(translator.text(MessageKey.COURSE_OPEN))
        open_button.setObjectName("courseOpenButton")
        open_button.clicked.connect(
            lambda checked=False, route=course.route: self.selected.emit(route)
        )
        action = QPushButton(translator.text(MessageKey.MODULE_TAB_ASSESSMENT))
        action.setProperty("buttonRole", "secondary")
        action.setObjectName(f"assessment{course.code}")
        action.clicked.connect(lambda: self.assessment.emit(course.code))
        actions = QHBoxLayout()
        actions.addWidget(open_button, 1)
        actions.addWidget(action)
        layout.addLayout(actions)
        materials = QPushButton(
            {
                AppLocale.SPANISH_SPAIN: "Materiales de clase",
                AppLocale.ENGLISH: "Class materials",
                AppLocale.DANISH_DENMARK: "Kursusmaterialer",
            }[translator.locale]
        )
        materials.setProperty("buttonRole", "secondary")
        materials.setObjectName(f"materials{course.code}")
        materials.clicked.connect(lambda: self._show_materials(course.code, translator))
        layout.addWidget(materials)

    def _show_materials(self, code: str, translator: Translator) -> None:
        from .course_materials_dialog import CourseMaterialsDialog

        dialog = CourseMaterialsDialog(code, translator, self)
        dialog.exec()
        dialog.deleteLater()

    def update_coverage(
        self, answered: set[str], spaced: set[tuple[str, str, str]] | None = None
    ) -> None:
        count = len(self._bank_ids & answered)
        self._progress.setValue(count)
        self._counter.setText(f"{self._label}   {count} / {len(self._bank_ids)}")
        recalled = len(self._targets.intersection(spaced or ()))
        self._recall.setText(f"{self._recall_text}   {recalled} / {len(self._targets)}")


class HomePage(QWidget):
    """Display localized registered courses and emit the selected route."""

    course_selected = Signal(str)
    assessment_selected = Signal(str)

    def __init__(
        self,
        courses: Iterable[CourseRegistration],
        translator: Translator,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        course_list = tuple(courses)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        root.addWidget(scroll)
        body = QWidget()
        body.setObjectName("courseDashboard")
        scroll.setWidget(body)
        layout = QVBoxLayout(body)
        layout.setContentsMargins(0, 0, 12, 16)
        layout.setSpacing(16)

        heading = QLabel(translator.text(MessageKey.HOME_HEADING))
        heading.setObjectName("sectionHeading")
        layout.addWidget(heading)

        description = QLabel(translator.text(MessageKey.HOME_DESCRIPTION))
        description.setObjectName("homeDescription")
        description.setWordWrap(True)
        layout.addWidget(description)

        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(14)

        for index, course in enumerate(course_list):
            card = CourseCard(course, translator)
            card.assessment.connect(self.assessment_selected.emit)
            card.selected.connect(self.course_selected.emit)
            grid.addWidget(card, index // 2, index % 2)

        layout.addLayout(grid)
        layout.addStretch(1)
