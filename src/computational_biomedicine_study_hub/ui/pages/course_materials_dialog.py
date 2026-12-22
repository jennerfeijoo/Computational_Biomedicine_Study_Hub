"""Read-only, local course file browser. A selection can reveal a folder only."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QObject, QRunnable, QSettings, Qt, QThreadPool, QUrl, Signal, Slot
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from ...content.course_material_profiles import COURSE_MATERIAL_PROFILES
from ...i18n import AppLocale, Translator
from ...learning.course_materials import (
    COURSE_FOLDERS,
    DEFAULT_ROOT,
    CourseIndex,
    index_course,
    material_path,
    search_text,
)
from ..theme import VisualTheme, palette_for, system_visual_theme

_ROOT_KEY = "materials/root"

_PRACTICE = {
    "DM857": (
        "Resuelve un ejercicio en Python. Prueba un caso límite y justifica tus decisiones antes de consultar el código de clase.",
        "Solve a Python exercise. Test an edge case and justify your choices before checking the class code.",
        "Løs en Python-opgave. Test et grænsetilfælde og begrund dine valg, før du ser undervisningens kode.",
    ),
    "DM847": (
        "Intenta un ejercicio sin apuntes. Compara tu razonamiento con la solución y explica una limitación del método.",
        "Try one exercise without notes. Compare your reasoning with the solution and explain one limitation of the method.",
        "Løs en opgave uden noter. Sammenlign din begrundelse med løsningen og forklar en begrænsning ved metoden.",
    ),
    "BMB830": (
        "Explica de memoria el método y sus supuestos. Comprueba tu respuesta con una diapositiva y un ejemplo en R.",
        "Explain the method and its assumptions from memory. Check your answer against a slide and an R example.",
        "Forklar metoden og dens antagelser uden noter. Tjek dit svar med et dias og et eksempel i R.",
    ),
    "BMB831": (
        "Elige una figura. Explica el diseño del estudio, los controles de calidad y qué conclusión permiten los datos.",
        "Choose a figure. Explain the study design, the quality checks and what the data let you conclude.",
        "Vælg en figur. Forklar studiedesignet, kvalitetskontrollen og hvad du kan konkludere ud fra data.",
    ),
}

_TOPICS = {
    "oral": ("Examen oral", "Oral exam", "Mundtlig eksamen"),
    "oop": ("Objetos y clases", "Objects and classes", "Objekter og klasser"),
    "algorithms": ("Algoritmos", "Algorithms", "Algoritmer"),
    "alignment": ("Secuencias y motivos", "Sequences and motifs", "Sekvenser og motiver"),
    "networks": ("Redes y genética", "Networks and genetics", "Netværk og genetik"),
    "models": ("Modelos y PCA", "Models and PCA", "Modeller og PCA"),
    "transcriptomics": ("Transcriptómica", "Transcriptomics", "Transkriptomik"),
    "proteomics": ("Proteómica", "Proteomics", "Proteomik"),
    "metabolomics": ("Metabolómica", "Metabolomics", "Metabolomik"),
    "statistics": ("Estadística", "Statistics", "Statistik"),
    "data": ("Datos y gráficos", "Data and plots", "Data og figurer"),
    "omics": ("Ómicas", "Omics", "Omik"),
    "project": ("Proyecto", "Project", "Projekt"),
    "exercises": ("Ejercicios", "Exercises", "Øvelser"),
    "general": ("Otros", "Other", "Andet"),
}


class _Signals(QObject):
    ready = Signal(object)


class _Scan(QRunnable):
    """Keep the scan independent of the dialog, even if it is closed early."""

    def __init__(self, root: Path, code: str) -> None:
        super().__init__()
        self.signals = _Signals()
        self.root = root
        self.code = code

    @Slot()
    def run(self) -> None:
        self.signals.ready.emit(index_course(self.root, self.code))


class CourseMaterialsDialog(QDialog):
    """Find materials by name without loading documents, notebooks or scripts."""

    def __init__(
        self,
        course_code: str,
        translator: Translator,
        parent: QWidget | None = None,
        *,
        settings: QSettings | None = None,
    ) -> None:
        super().__init__(parent)
        self._code = course_code
        self._locale = translator.locale
        self._settings = settings if settings is not None else QSettings()
        self._root = Path(str(self._settings.value(_ROOT_KEY, str(DEFAULT_ROOT))))
        self._index: CourseIndex | None = None
        self._searchable: list[str] = []
        self._topics = {key: self._text(*names) for key, names in _TOPICS.items()}
        t = self._text
        self.setObjectName("courseMaterialsDialog")
        self.setWindowTitle(
            f"{course_code} · " + t("Materiales locales", "Local materials", "Lokale materialer")
        )
        self.resize(880, 570)
        theme = parent.window().property("visualTheme") if parent is not None else None
        palette = palette_for(
            VisualTheme(theme) if theme in ("light", "dark") else system_visual_theme()
        )
        self.setStyleSheet(
            f"QDialog#courseMaterialsDialog {{ background: {palette.window}; color: {palette.text}; }}"
            f"QTreeWidget, QHeaderView::section {{ background: {palette.surface}; color: {palette.text};"
            f" border: 1px solid {palette.border}; padding: 5px; }}"
            "QTreeWidget::item { padding: 5px; }"
            f"QTreeWidget::item:selected {{ background: {palette.accent_soft}; color: {palette.text}; }}"
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(10)
        profile = COURSE_MATERIAL_PROFILES[course_code]
        focus = QLabel(f"{course_code}  ·  {profile.assessment_focus.for_locale(self._locale)}")
        focus.setObjectName("courseCardTitle")
        focus.setWordWrap(True)
        layout.addWidget(focus)
        practice = QLabel(t(*_PRACTICE[course_code]))
        practice.setWordWrap(True)
        layout.addWidget(practice)
        hint = QLabel(
            t(
                "Los temas y las posibles soluciones se estiman por el nombre. La aplicación solo abre carpetas.",
                "Topics and possible solutions are inferred from names. The app only opens folders.",
                "Emner og mulige løsninger er anslået ud fra navne. Appen åbner kun mapper.",
            )
        )
        hint.setWordWrap(True)
        hint.setProperty("semanticTone", "muted")
        layout.addWidget(hint)
        folders = QHBoxLayout()
        self._path = QLineEdit()
        self._path.setAccessibleName(t("Carpeta del curso", "Course folder", "Kursusmappe"))
        self._path.setReadOnly(True)
        folders.addWidget(self._path, 1)
        self._choose = QPushButton(t("Elegir CURSOS…", "Choose CURSOS…", "Vælg CURSOS…"))
        self._choose.setObjectName("chooseCourseRoot")
        self._choose.clicked.connect(self._pick_root)
        self._refresh = QPushButton(t("Actualizar", "Refresh", "Opdater"))
        self._refresh.setObjectName("refreshMaterials")
        self._refresh.clicked.connect(self._scan)
        for button in (self._choose, self._refresh):
            button.setAutoDefault(False)
            button.setProperty("buttonRole", "secondary")
            folders.addWidget(button)
        layout.addLayout(folders)
        tools = QHBoxLayout()
        self._query = QLineEdit()
        self._query.setObjectName("materialSearch")
        self._query.setPlaceholderText(
            t(
                "Buscar nombre, carpeta o tema",
                "Find a name, folder or topic",
                "Søg efter navn, mappe eller emne",
            )
        )
        self._query.setAccessibleName(self._query.placeholderText())
        self._query.setClearButtonEnabled(True)
        tools.addWidget(self._query, 1)
        self._topic = QComboBox()
        self._topic.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
        self._topic.setMinimumWidth(204)
        self._topic.setObjectName("materialTopic")
        self._topic.setAccessibleName(t("Tema", "Topic", "Emne"))
        tools.addWidget(self._topic)
        self._solutions = QCheckBox(
            t("Mostrar posibles soluciones", "Show possible solutions", "Vis mulige løsninger")
        )
        self._solutions.setObjectName("showMaterialSolutions")
        tools.addWidget(self._solutions)
        layout.addLayout(tools)
        self._files = QTreeWidget()
        self._files.setObjectName("materialResults")
        self._files.setRootIsDecorated(False)
        self._files.setUniformRowHeights(True)
        self._files.setHeaderLabels(
            [
                t("Archivo", "File", "Fil"),
                t("Tema", "Topic", "Emne"),
                t("Carpeta", "Folder", "Mappe"),
            ]
        )
        self._files.header().setStretchLastSection(False)
        self._files.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self._files.setColumnWidth(1, 180)
        self._files.setColumnWidth(2, 200)
        layout.addWidget(self._files, 1)
        actions = QHBoxLayout()
        self._status = QLabel()
        self._status.setObjectName("materialsStatus")
        self._status.setWordWrap(True)
        self._status.setTextFormat(Qt.TextFormat.PlainText)
        actions.addWidget(self._status, 1)
        self._reveal = QPushButton(t("Abrir carpeta", "Open folder", "Åbn mappe"))
        self._reveal.setObjectName("revealMaterialFolder")
        self._reveal.setProperty("buttonRole", "primary")
        self._reveal.setAutoDefault(False)
        self._reveal.clicked.connect(self._open_folder)
        actions.addWidget(self._reveal)
        close = QPushButton(t("Cerrar", "Close", "Luk"))
        close.setProperty("buttonRole", "secondary")
        close.setAutoDefault(False)
        close.clicked.connect(self.reject)
        actions.addWidget(close)
        layout.addLayout(actions)
        self._query.textChanged.connect(self._filter)
        self._topic.currentIndexChanged.connect(self._filter)
        self._solutions.toggled.connect(self._filter)
        self._files.itemActivated.connect(self._open_folder)
        self._query.setFocus()
        self._scan()

    def _text(self, es: str, en: str, da: str) -> str:
        return {AppLocale.SPANISH_SPAIN: es, AppLocale.ENGLISH: en, AppLocale.DANISH_DENMARK: da}[
            self._locale
        ]

    @Slot()
    def _pick_root(self) -> None:
        caption = self._text(
            "Elige la carpeta que contiene las asignaturas",
            "Choose the folder containing your courses",
            "Vælg mappen med dine kurser",
        )
        selected = QFileDialog.getExistingDirectory(
            self,
            caption,
            str(self._root),
            QFileDialog.Option.ShowDirsOnly | QFileDialog.Option.DontResolveSymlinks,
        )
        if selected:
            self._root = Path(selected)
            self._scan()

    @Slot()
    def _scan(self) -> None:
        self._index = None
        self._files.clear()
        self._reveal.setEnabled(False)
        self._choose.setEnabled(False)
        self._refresh.setEnabled(False)
        self._path.setText(str(self._root / COURSE_FOLDERS[self._code]))
        self._status.setText(
            self._text("Buscando materiales…", "Finding materials…", "Finder materialer…")
        )
        worker = _Scan(self._root, self._code)
        worker.signals.ready.connect(self._loaded, Qt.ConnectionType.QueuedConnection)
        QThreadPool.globalInstance().start(worker)

    @Slot(object)
    def _loaded(self, index: CourseIndex) -> None:
        self._refresh.setEnabled(True)
        self._choose.setEnabled(True)
        self._path.setText(str(index.folder))
        topic = self._topic.currentData()
        self._topic.clear()
        self._topic.addItem(self._text("Todos los temas", "All topics", "Alle emner"), "")
        for key in sorted({m.topic for m in index.items}, key=self._topics.__getitem__):
            self._topic.addItem(self._topics[key], key)
        self._topic.setCurrentIndex(max(0, self._topic.findData(topic)))
        if not index.available:
            expected = COURSE_FOLDERS[self._code]
            self._status.setText(
                self._text(
                    f"Elige una carpeta local que contenga «{expected}» o «{self._code}».",
                    f"Choose a local folder containing “{expected}” or “{self._code}”.",
                    f"Vælg en lokal mappe med “{expected}” eller “{self._code}”.",
                )
            )
            return
        if self._root != Path(str(self._settings.value(_ROOT_KEY, str(DEFAULT_ROOT)))):
            self._settings.setValue(_ROOT_KEY, str(self._root))
        self._index = index
        self._searchable = []
        for m in index.items:
            label = self._topics[m.topic]
            name = m.path.name
            if m.solution:
                name = (
                    self._text("[Posible solución] ", "[Possible solution] ", "[Mulig løsning] ")
                    + name
                )
            row = QTreeWidgetItem([name, label, m.path.parent.name or index.folder.name])
            row.setToolTip(0, str(m.path))
            row.setToolTip(2, str(index.folder / m.path.parent))
            self._files.addTopLevelItem(row)
            self._searchable.append(search_text(f"{m.path} {label}"))
        self._filter()

    @Slot()
    def _filter(self) -> None:
        if self._index is None:
            return
        words = search_text(self._query.text()).split()
        topic = self._topic.currentData()
        first: QTreeWidgetItem | None = None
        count = 0
        for i, m in enumerate(self._index.items):
            show = (
                (not m.solution or self._solutions.isChecked())
                and (not topic or m.topic == topic)
                and all(word in self._searchable[i] for word in words)
            )
            row = self._files.topLevelItem(i)
            assert row is not None
            row.setHidden(not show)
            if show:
                first = first or row
                count += 1
        if first is not None:
            self._files.setCurrentItem(first)
        else:
            self._files.clearSelection()
        self._reveal.setEnabled(first is not None)
        status = f"{count} / {len(self._index.items)}"
        if count == 0:
            status += self._text(" · Sin coincidencias", " · No matches", " · Ingen resultater")
        if self._index.partial:
            status += self._text(" · Lista parcial", " · Partial list", " · Ufuldstændig liste")
        self._status.setText(status)

    @Slot()
    def _open_folder(self) -> None:
        row = self._files.currentItem()
        if self._index is None or row is None or row.isHidden():
            return
        material = self._index.items[self._files.indexOfTopLevelItem(row)]
        path = material_path(self._index.folder, material)
        if path is None or not QDesktopServices.openUrl(QUrl.fromLocalFile(str(path.parent))):
            self._status.setText(
                self._text(
                    "No se pudo abrir la carpeta. Actualiza la lista.",
                    "Could not open the folder. Refresh the list.",
                    "Mappen kunne ikke åbnes. Opdater listen.",
                )
            )
