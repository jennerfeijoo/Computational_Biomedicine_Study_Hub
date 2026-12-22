"""Read the supplied exercises without executing document content or external code."""

from __future__ import annotations

import json
from pathlib import Path

from PySide6.QtCore import QSettings, QSignalBlocker
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from ...content.bmb830 import exam_2026
from ...i18n import AppLocale

_CHAPTERS = (
    "R Basics",
    "More advanced R",
    "Distributions",
    "Data modeling",
    "Statistical testing",
    "Pattern recognition",
    "Quantitative Omics",
)
_PREFIX = "assessment/bmb830_r/"


class ExerciseReader(QWidget):
    """Preserve exercise identity, draft, reading mode and review status independently."""

    def __init__(self, locale: AppLocale, settings: QSettings) -> None:
        super().__init__()
        self._settings = settings
        self._locale = locale
        resources = Path(exam_2026.__file__).parent / "exercises"
        self._exercises: list[dict[str, str]] = json.loads(
            (resources / "catalogue.json").read_text(encoding="utf-8")
        )["exercises"]
        layout = QVBoxLayout(self)
        self._selector = QComboBox()
        self._selector.setObjectName("bmb830RExerciseSelector")
        for exercise in self._exercises:
            number = exercise["number"]
            self._selector.addItem(
                f"{number}  ·  {_CHAPTERS[int(number.split('.')[0]) - 1]}", number
            )
        self._previous = QPushButton("←")
        self._next = QPushButton("→")
        self._previous.setAccessibleName(self._text("Anterior", "Previous", "Forrige"))
        self._next.setAccessibleName(self._text("Siguiente", "Next", "Næste"))
        self._previous.clicked.connect(
            lambda: self._selector.setCurrentIndex(self._selector.currentIndex() - 1)
        )
        self._next.clicked.connect(
            lambda: self._selector.setCurrentIndex(self._selector.currentIndex() + 1)
        )
        nav = QHBoxLayout()
        nav.addWidget(self._previous)
        nav.addWidget(self._selector, 1)
        nav.addWidget(self._next)
        layout.addLayout(nav)

        self._solution = QCheckBox(self._text("Mostrar solución", "Show solution", "Vis løsning"))
        self._solution.setObjectName("exerciseSolution")
        self._solution.toggled.connect(self._display)
        self._reviewed = QCheckBox(self._text("Revisado", "Reviewed", "Gennemgået"))
        self._reviewed.setObjectName("exerciseReviewed")
        self._reviewed.toggled.connect(self._mark)
        self._count = QLabel()
        self._count.setObjectName("exerciseCount")
        controls = QHBoxLayout()
        controls.addWidget(self._solution)
        controls.addStretch()
        controls.addWidget(self._reviewed)
        controls.addWidget(self._count)
        layout.addLayout(controls)

        notice = QLabel(
            self._text(
                "El CSV distingue Control y Treatment 1. Verifica los metadatos antes de interpretar el contraste de las columnas 5–8 frente a 1–4 como subtipos de cáncer.",
                "The CSV labels are Control and Treatment 1. Verify metadata before interpreting columns 5–8 versus 1–4 as cancer subtypes.",
                "CSV-filen angiver Control og Treatment 1. Kontrollér metadata, før kolonne 5–8 sammenlignet med 1–4 fortolkes som kræftundertyper.",
            )
        )
        notice.setWordWrap(True)
        notice.setProperty("semanticTone", "warning")
        self._notice = notice
        layout.addWidget(notice)
        self._reader = QTextBrowser()
        self._reader.setObjectName("bmb830RExerciseReader")
        self._reader.setSearchPaths([str(resources)])
        self._reader.setOpenExternalLinks(False)
        self._reader.setOpenLinks(False)
        self._reader.setMinimumHeight(140)
        layout.addWidget(self._reader, 1)

        self._draft = QPlainTextEdit()
        self._draft.setObjectName("exerciseDraft")
        self._draft.setMaximumHeight(96)
        self._draft.setPlaceholderText(
            self._text(
                "Escribe tu solución o tus notas. Se guardan en este equipo.",
                "Write your solution or notes. Saved on this computer.",
                "Skriv din løsning eller dine noter. De gemmes på denne computer.",
            )
        )
        self._draft.textChanged.connect(self._save)
        layout.addWidget(self._draft)
        source = QLabel(
            self._text(
                "Lectura sin conexión · Código y resultados originales sin ejecutar",
                "Offline reader · Original code and recorded output",
                "Offline læsning · Oprindelig kode og gemte resultater",
            )
            + "   ·   Veit Schwämmle"
        )
        source.setWordWrap(True)
        source.setProperty("semanticTone", "muted")
        layout.addWidget(source)
        self._selector.setCurrentIndex(
            max(0, self._selector.findData(settings.value(_PREFIX + "last", "1.1")))
        )
        self._selector.currentIndexChanged.connect(self._load)
        self._load()

    def _text(self, es: str, en: str, da: str) -> str:
        return {AppLocale.SPANISH_SPAIN: es, AppLocale.ENGLISH: en, AppLocale.DANISH_DENMARK: da}[
            self._locale
        ]

    def _save(self) -> None:
        self._settings.setValue(_PREFIX + "draft/" + self._number, self._draft.toPlainText())

    def _mark(self) -> None:
        self._settings.setValue(_PREFIX + "done/" + self._number, self._reviewed.isChecked())
        self._update_count()

    def _update_count(self) -> None:
        count = sum(
            bool(self._settings.value(_PREFIX + "done/" + e["number"], False, type=bool))
            for e in self._exercises
        )
        self._count.setText(f"{count} / {len(self._exercises)}")

    def _load(self) -> None:
        self._number = str(self._selector.currentData())
        with QSignalBlocker(self._solution):
            self._solution.setChecked(
                bool(self._settings.value(_PREFIX + "solution/" + self._number, False, type=bool))
            )
        self._settings.setValue(_PREFIX + "last", self._number)
        self._previous.setEnabled(self._selector.currentIndex() > 0)
        self._next.setEnabled(self._selector.currentIndex() + 1 < len(self._exercises))
        self._notice.setVisible(self._number in {"7.4", "7.5"})
        with QSignalBlocker(self._draft), QSignalBlocker(self._reviewed):
            self._draft.setPlainText(
                str(self._settings.value(_PREFIX + "draft/" + self._number, ""))
            )
            self._reviewed.setChecked(
                bool(self._settings.value(_PREFIX + "done/" + self._number, False, type=bool))
            )
        self._update_count()
        self._display()
        self._reader.verticalScrollBar().setValue(0)

    def _display(self) -> None:
        show = self._solution.isChecked()
        self._settings.setValue(_PREFIX + "solution/" + self._number, show)
        markup = self._exercises[self._selector.currentIndex()]["html"]
        prompt, separator, answer = markup.partition("CautionSolution")
        text = prompt.replace("TipCheckpoint", "<h3>Checkpoint</h3>")
        if show and separator:
            text += "<h3>Solution</h3>" + answer
        scroll = self._reader.verticalScrollBar().value()
        self._reader.setHtml(text)
        self._reader.verticalScrollBar().setValue(scroll)

    def mentor_context(self) -> str:
        return self._reader.toPlainText()[:4000]
