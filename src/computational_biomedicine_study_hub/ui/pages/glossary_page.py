"""Search the actual localized concepts and jump directly to their module."""

from __future__ import annotations

from html import escape
from unicodedata import combining, normalize

from PySide6.QtCore import QSettings, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QPushButton,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from ...content.models import ConceptBlock, LearningModule
from ...i18n import AppLocale
from ...learning.module_catalog import modules_for_locale


def _fold(value: str) -> str:
    return "".join(ch for ch in normalize("NFKD", value.casefold()) if not combining(ch))


class GlossaryPage(QWidget):
    """Filter by subject or words in the title, explanation, or key points."""

    open_module = Signal(str, str, int, str)

    def __init__(self, locale: AppLocale, settings: QSettings) -> None:
        super().__init__()
        self.setObjectName("glossaryPage")
        self._settings = settings
        self._matches: list[tuple[LearningModule, ConceptBlock]] = []
        all_courses, prompt, action, self._empty = {
            AppLocale.SPANISH_SPAIN: (
                "Todas las asignaturas",
                "Buscar conceptos o palabras clave",
                "Ver conceptos del módulo",
                "Sin resultados. Prueba otra palabra o cambia de asignatura.",
            ),
            AppLocale.ENGLISH: (
                "All courses",
                "Search concepts or keywords",
                "Open module concepts",
                "No matches. Try another word or change course.",
            ),
            AppLocale.DANISH_DENMARK: (
                "Alle kurser",
                "Søg efter begreber eller nøgleord",
                "Åbn modulets begreber",
                "Ingen resultater. Prøv et andet ord eller skift kursus.",
            ),
        }[locale]
        modules = modules_for_locale(locale)
        self._index = [
            (
                module,
                concept,
                _fold(
                    " ".join(
                        (
                            module.course_code,
                            module.title,
                            concept.title,
                            concept.body,
                            *concept.key_points,
                        )
                    )
                ),
            )
            for module in modules
            for concept in module.concepts
        ]
        self._search = QLineEdit()
        self._search.setObjectName("glossarySearch")
        self._search.setPlaceholderText(prompt)
        self._search.setAccessibleName(prompt)
        self._search.setClearButtonEnabled(True)
        self._search.setText(str(settings.value("glossary/search", "")))
        self._course = QComboBox()
        self._course.addItem(all_courses, "")
        for code in dict.fromkeys(m.course_code for m in modules):
            self._course.addItem(code, code)
        self._course.setCurrentIndex(
            max(0, self._course.findData(settings.value("glossary/course", "")))
        )
        self._results = QListWidget()
        self._results.setObjectName("glossaryResults")
        self._results.setWordWrap(True)
        self._count = QLabel()
        self._details = QTextBrowser()
        self._details.setObjectName("glossaryDefinition")
        self._details.setOpenLinks(False)
        self._open = QPushButton(action)
        self._open.setProperty("buttonRole", "primary")
        self._open.clicked.connect(self._jump)
        self._results.itemActivated.connect(self._jump)
        self._results.currentRowChanged.connect(self._show)
        self._search.textChanged.connect(self._filter)
        self._course.currentIndexChanged.connect(self._filter)
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        tools = QHBoxLayout()
        tools.addWidget(self._course)
        tools.addWidget(self._search, 1)
        tools.addWidget(self._count)
        root.addLayout(tools)
        body = QHBoxLayout()
        body.addWidget(self._results, 2)
        detail = QVBoxLayout()
        detail.addWidget(self._details, 1)
        detail.addWidget(self._open)
        body.addLayout(detail, 3)
        root.addLayout(body, 1)
        self._filter()

    def _filter(self) -> None:
        course = self._course.currentData()
        words = _fold(self._search.text()).split()
        self._settings.setValue("glossary/search", self._search.text())
        self._settings.setValue("glossary/course", course)
        self._results.clear()
        self._matches = [
            (m, c)
            for m, c, text in self._index
            if (not course or m.course_code == course) and all(word in text for word in words)
        ]
        self._count.setText(f"{len(self._matches)} / {len(self._index)}")
        for module, concept in self._matches:
            self._results.addItem(f"{module.course_code}  ·  {concept.title}")
        self._open.setEnabled(bool(self._matches))
        if self._matches:
            self._results.setCurrentRow(0)
        else:
            self._details.setPlainText(self._empty)

    def _show(self, row: int) -> None:
        if row >= 0:
            module, concept = self._matches[row]
            points = "".join(f"<li>{escape(point)}</li>" for point in concept.key_points)
            self._details.setHtml(
                f"<small>{module.course_code} · {escape(module.title)}</small><h2>{escape(concept.title)}</h2>"
                f"<p>{escape(concept.body)}</p><ul>{points}</ul>"
            )

    def _jump(self) -> None:
        row = self._results.currentRow()
        if row >= 0:
            module, _ = self._matches[row]
            self.open_module.emit(f"course/{module.course_code.lower()}", module.module_id, 1, "")
