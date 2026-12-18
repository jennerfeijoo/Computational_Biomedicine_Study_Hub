"""Offline retrieval cards and background services for optional local AI."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from html import escape

from PySide6.QtCore import QObject, QRunnable, QSettings, Qt, QThreadPool, Signal, Slot
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from ...i18n import AppLocale
from ...integrations.ollama import OllamaConfig
from ...integrations.ollama_chat import OllamaChatClient
from ...learning.module_catalog import module_by_id, modules_for_course
from ...learning.smart_assessment_service import SmartAssessmentService
from ...storage.ai_learning_store import AILearningStore


@dataclass(frozen=True, slots=True)
class _AsyncResult:
    value: object
    error: Exception | None = None


class _Signals(QObject):
    completed = Signal(object)


class _Worker(QRunnable):
    """Own a separate SQLite connection on the thread that actually uses it."""

    def __init__(
        self,
        database: str,
        settings: QSettings,
        locale: AppLocale,
        operation: Callable[[SmartAssessmentService], object],
    ) -> None:
        super().__init__()
        self.signals = _Signals()
        self._database = database
        self._url = str(settings.value("ollama/base_url", ""))
        self._model = str(settings.value("ollama/model", ""))
        self._language = f" Write learner-facing text in {locale.native_name}."
        self._operation = operation

    @Slot()
    def run(self) -> None:
        try:
            with AILearningStore(self._database) as store:
                service = SmartAssessmentService(
                    store,
                    client=OllamaChatClient(OllamaConfig(base_url=self._url)),
                    model=self._model,
                    language=self._language,
                )
                result = _AsyncResult(self._operation(service))
        except Exception as exc:
            result = _AsyncResult(None, exc)
        self.signals.completed.emit(result)


class StudyPage(QWidget):
    """Read current preferences on each request. Qt disconnects deleted pages."""

    def __init__(
        self,
        store: AILearningStore,
        locale: AppLocale,
        settings: QSettings | None,
        parent: QWidget | None,
    ) -> None:
        super().__init__(parent)
        self._store = store
        self._locale = locale
        self._settings = settings if settings is not None else QSettings()

    def _run(
        self,
        operation: Callable[[SmartAssessmentService], object],
        done: Callable[[_AsyncResult], None],
    ) -> None:
        worker = _Worker(self._store.database, self._settings, self._locale, operation)
        worker.signals.completed.connect(done, Qt.ConnectionType.QueuedConnection)
        QThreadPool.globalInstance().start(worker)

    def _text(self, es: str, en: str, da: str) -> str:
        return {AppLocale.SPANISH_SPAIN: es, AppLocale.ENGLISH: en, AppLocale.DANISH_DENMARK: da}[
            self._locale
        ]


class FlashcardsPage(StudyPage):
    """Always provide authored cards and keep any generated cards available."""

    def __init__(
        self,
        store: AILearningStore,
        locale: AppLocale,
        parent: QWidget | None = None,
        *,
        settings: QSettings | None = None,
    ) -> None:
        super().__init__(store, locale, settings, parent)
        self.setObjectName("flashcardsPage")
        self._cards: list[tuple[str, str, str]] = []
        self._course = QComboBox()
        self._module = QComboBox()
        self._module.setMinimumContentsLength(12)
        self._module.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self._course.addItems(["DM857", "DM847", "BMB830", "BMB831"])
        self._course.setCurrentText(str(self._settings.value("cards/course", "DM857")))
        self._course.currentTextChanged.connect(self._refresh_modules)
        self._module.currentIndexChanged.connect(self._load_cards)

        self._status = QLabel()
        self._status.setTextFormat(Qt.TextFormat.PlainText)
        self._status.setWordWrap(True)
        self._card = QTextBrowser()
        self._card.setObjectName("flashcardContent")
        self._card.setOpenLinks(False)
        self._generate = QPushButton(
            self._text(
                "Generar más con Ollama", "Generate more with Ollama", "Opret flere med Ollama"
            )
        )
        self._generate.clicked.connect(self._generate_cards)
        self._previous = QPushButton(self._text("← Anterior", "← Previous", "← Forrige"))
        self._next = QPushButton(self._text("Siguiente →", "Next →", "Næste →"))
        for button in (self._previous, self._next, self._generate):
            button.setProperty("buttonRole", "secondary")
        self._previous.clicked.connect(lambda: self._move(-1))
        self._next.clicked.connect(lambda: self._move(1))
        self._reveal = QPushButton()
        self._reveal.setCheckable(True)
        self._reveal.setProperty("buttonRole", "primary")
        self._reveal.clicked.connect(self._render)
        controls = QHBoxLayout()
        controls.addWidget(self._course)
        controls.addWidget(self._module, 1)
        navigation = QHBoxLayout()
        navigation.addWidget(self._previous)
        navigation.addWidget(self._reveal, 1)
        navigation.addWidget(self._next)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addLayout(controls)
        layout.addWidget(self._status)
        layout.addWidget(self._card, 1)
        layout.addLayout(navigation)
        layout.addWidget(self._generate)
        self._refresh_modules(self._course.currentText())

    def _refresh_modules(self, course: str) -> None:
        self._settings.setValue("cards/course", course)
        self._module.blockSignals(True)
        self._module.clear()
        for module in modules_for_course(course, self._locale):
            self._module.addItem(module.title, module.module_id)
        self._module.setCurrentIndex(
            max(0, self._module.findData(self._settings.value(f"cards/{course}/module", "")))
        )
        self._module.blockSignals(False)
        self._load_cards()

    def _load_cards(self) -> None:
        course = self._course.currentText()
        module_id = str(self._module.currentData())
        self._settings.setValue(f"cards/{course}/module", module_id)
        self._key = f"cards/{course}/{module_id}/last"
        module = module_by_id(course, module_id, self._locale)
        self._cards = [
            (c.concept_id, c.title, c.body + "\n\n" + "\n".join("• " + p for p in c.key_points))
            for c in module.concepts
        ]
        self._authored = len(self._cards)
        self._cards.extend(
            (c.card_id, c.front, c.back) for c in self._store.list_flashcards(course, module_id)
        )
        last = self._settings.value(self._key, "")
        self._index = next((i for i, card in enumerate(self._cards) if card[0] == last), 0)
        self._move(0)

    def _move(self, delta: int) -> None:
        self._index = max(0, min(len(self._cards) - 1, self._index + delta))
        self._reveal.setChecked(False)
        self._render()

    def _render(self) -> None:
        key, front, back = self._cards[self._index]
        self._settings.setValue(self._key, key)
        source = (
            self._text("Concepto del temario", "Course concept", "Kursusbegreb")
            if self._index < self._authored
            else self._text("Generada por IA", "AI-generated", "AI-genereret")
        )
        self._status.setText(f"{source}   ·   {self._index + 1} / {len(self._cards)}")
        self._previous.setEnabled(self._index > 0)
        self._next.setEnabled(self._index + 1 < len(self._cards))
        revealed = self._reveal.isChecked()
        self._reveal.setText(
            self._text("Ocultar respuesta", "Hide answer", "Skjul svar")
            if revealed
            else self._text("Mostrar respuesta", "Show answer", "Vis svar")
        )
        heading = escape(front).replace("\n", "<br>")
        if revealed:
            self._card.setHtml(f"<h2>{heading}</h2><p>{escape(back).replace(chr(10), '<br>')}</p>")
        else:
            hint = (
                self._text(
                    "Explica este concepto con tus palabras",
                    "Explain this concept in your own words",
                    "Forklar begrebet med dine egne ord",
                )
                if self._index < self._authored
                else self._text("Recuerda la respuesta", "Recall the answer", "Husk svaret")
            )
            self._card.setHtml(f'<div align="center"><br><br><p>{hint}</p><h1>{heading}</h1></div>')

    def _generate_cards(self) -> None:
        module = module_by_id(
            self._course.currentText(), str(self._module.currentData()), self._locale
        )
        self._generate.setEnabled(False)
        self._course.setEnabled(False)
        self._module.setEnabled(False)
        self._status.setText(self._text("Generando…", "Generating…", "Genererer…"))
        self._run(lambda service: service.generate_flashcards(module), self._generation_finished)

    @Slot(object)
    def _generation_finished(self, result: _AsyncResult) -> None:
        self._generate.setEnabled(True)
        self._course.setEnabled(True)
        self._module.setEnabled(True)
        if result.error is not None:
            self._status.setText(
                self._text(
                    "Revisa el modelo en Configuración. ",
                    "Check your model in Settings. ",
                    "Kontrollér modellen i indstillingerne. ",
                )
                + str(result.error)
            )
            return
        self._load_cards()
