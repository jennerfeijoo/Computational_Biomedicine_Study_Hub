"""Main application window, navigation shell and immediate preferences."""

from __future__ import annotations

from PySide6.QtCore import QByteArray, QSettings, Slot
from PySide6.QtGui import QCloseEvent, QResizeEvent
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QStackedWidget,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from ..courses import COURSES, CourseRegistration
from ..i18n import (
    AppLocale,
    LanguageController,
    MessageKey,
    UiCopyKey,
    ui_text,
)
from ..i18n.tutor_chat_copy import TutorChatCopyKey, tutor_chat_text
from ..learning.mentor_context import build_module_mentor_context
from ..learning.progress_service import LearningProgressService
from ..storage import MentorJournalStore, SQLiteProgressStore
from .assessment_registry import ASSESSMENT_REGISTRATIONS, AssessmentRegistration
from .course_page_protocol import ModularCoursePageProtocol
from .header import PageHeader
from .navigation import NavigationSidebar
from .pages.assessments_page import AssessmentsPage
from .pages.computational_labs_page import ComputationalLabsPage
from .pages.glossary_page import GlossaryPage
from .pages.home_page import CourseCard, HomePage
from .pages.learning_path_page import LearningPathPage
from .pages.ollama_settings_page import OllamaSettingsPage
from .pages.placeholder_page import PlaceholderPage
from .pages.resumable_review_page import ReviewPage
from .routes import (
    PageDescriptor,
    RouteId,
    RouteLike,
    localized_page_descriptors,
    route_value,
)
from .styles import build_application_stylesheet
from .theme import AppearanceMode, ThemeController, VisualTheme
from .widgets.floating_tutor_chat import (
    FloatingTutorChat,
    TutorSelectionEventFilter,
    position_floating_tutor,
)

StudyLocation = tuple[int, int]


class MainWindow(QMainWindow):
    """Provide localized navigation, themed course hosting and learning-state access."""

    def __init__(
        self,
        parent: QWidget | None = None,
        *,
        settings: QSettings | None = None,
        progress_store: SQLiteProgressStore | None = None,
    ) -> None:
        super().__init__(parent)
        self.resize(1200, 760)
        self.setMinimumSize(960, 640)

        self._settings = settings if settings is not None else QSettings()
        self._progress_store = progress_store
        self._recorder = LearningProgressService(progress_store) if progress_store else None
        self._mentor_journal_store = (
            MentorJournalStore.for_progress_store(progress_store)
            if progress_store is not None
            else None
        )
        self._theme = ThemeController(self._settings, self)
        self._theme.theme_changed.connect(self._apply_theme)
        self._apply_theme(self._theme.theme.value)
        self._language = LanguageController(self._settings, self)
        self._translator = self._language.translator
        self._courses: tuple[CourseRegistration, ...] = COURSES
        self._pages: dict[str, QWidget] = {}
        self._descriptors: dict[str, PageDescriptor] = localized_page_descriptors(self._translator)

        self._navigation = NavigationSidebar(self._courses, self._translator)
        self._navigation.route_selected.connect(self._on_route_selected)
        self._header = PageHeader(self._language.locale)
        self._header.language_selected.connect(self._language.set_locale)
        self._language.locale_changed.connect(self._apply_locale)
        self._stack = QStackedWidget()
        self._stack.setObjectName("mainPageStack")

        content = QWidget()
        content.setObjectName("mainContentArea")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(24, 18, 24, 18)
        content_layout.setSpacing(15)
        content_layout.addWidget(self._header)
        content_layout.addWidget(self._stack, 1)

        shell = QWidget()
        shell.setObjectName("applicationShell")
        shell_layout = QHBoxLayout(shell)
        shell_layout.setContentsMargins(0, 0, 0, 0)
        shell_layout.setSpacing(0)
        shell_layout.addWidget(self._navigation)
        shell_layout.addWidget(content, 1)
        self.setCentralWidget(shell)

        self._set_window_title()
        self._answered = {
            str(key).removeprefix("practice/items/")
            for key in self._settings.allKeys()
            if key.startswith("practice/items/")
        }
        if progress_store is not None:
            self._answered.update(progress_store.attempted_item_ids())
        self._register_pages()
        self._restore_window_state()
        self.navigate(self._stored_route())

        self._tutor_launcher = self._navigation.launcher
        self._tutor_launcher.clicked.connect(self._show_floating_tutor)
        self._floating_tutor = FloatingTutorChat(
            settings=self._settings,
            context_provider=self._tutor_context,
            locale=self._language.locale,
            journal_store=self._mentor_journal_store,
            parent=self,
        )
        self._selection_tutor_filter = TutorSelectionEventFilter(
            self._floating_tutor,
            locale=self._language.locale,
            parent=self,
        )
        application = QApplication.instance()
        if isinstance(application, QApplication):
            application.installEventFilter(self._selection_tutor_filter)
        self._retranslate_tutor_controls()
        position_floating_tutor(self._floating_tutor, self._tutor_launcher, self)

    @property
    def current_route(self) -> RouteId | str:
        """Return the route associated with the current page."""

        current = self._stack.currentWidget()
        for route, page in self._pages.items():
            if page is current:
                try:
                    return RouteId(route)
                except ValueError:
                    return route
        return RouteId.HOME

    @property
    def current_locale(self) -> AppLocale:
        """Return the active persisted application locale."""

        return self._language.locale

    @property
    def current_appearance(self) -> AppearanceMode:
        """Return the persisted appearance preference."""

        return self._theme.mode

    @property
    def current_theme(self) -> VisualTheme:
        """Return the concrete theme currently rendered by the shell."""

        return self._theme.theme

    @property
    def theme_controller(self) -> ThemeController:
        """Return the shared application-wide appearance controller."""

        return self._theme

    @property
    def floating_tutor(self) -> FloatingTutorChat:
        """Return the application-wide contextual tutor panel."""

        return self._floating_tutor

    def set_appearance(self, mode: AppearanceMode | str) -> bool:
        """Apply and persist a new appearance preference immediately."""

        return self._theme.set_mode(mode)

    def navigate(self, route: RouteLike) -> None:
        """Switch to a registered route and persist the selection."""

        self._remember_location()
        key = route_value(route)
        page = self._pages.get(key)
        if page is None:
            key = RouteId.HOME.value
            page = self._pages[key]

        if isinstance(page, HomePage):
            spaced = None
            if self._progress_store is not None:
                self._answered.update(self._progress_store.attempted_item_ids())
                spaced = self._progress_store.spaced_recall_keys()
            for card in page.findChildren(CourseCard):
                card.update_coverage(self._answered, spaced)
        if isinstance(page, ReviewPage):
            page.refresh()
        if isinstance(page, LearningPathPage):
            page.refresh()

        descriptor = self._descriptors[key]
        self._stack.setCurrentWidget(page)
        self._header.set_text(descriptor.title, descriptor.subtitle)
        self._navigation.set_active_route(key)
        self._settings.setValue("navigation/last_route", key)
        if hasattr(self, "_floating_tutor") and self._floating_tutor.isVisible():
            self._floating_tutor.refresh_context()

    def resizeEvent(self, event: QResizeEvent) -> None:  # noqa: N802
        """Keep the floating tutor anchored to the lower-right corner."""

        super().resizeEvent(event)
        if hasattr(self, "_floating_tutor"):
            position_floating_tutor(self._floating_tutor, self._tutor_launcher, self)

    def closeEvent(self, event: QCloseEvent) -> None:  # noqa: N802
        """Persist geometry and active learner work before the window closes."""

        self._remember_location()
        self._persist_review_session()
        self._persist_assessments()
        self._persist_labs()
        if hasattr(self, "_floating_tutor"):
            self._floating_tutor.cancel_request()
        application = QApplication.instance()
        if isinstance(application, QApplication) and hasattr(self, "_selection_tutor_filter"):
            application.removeEventFilter(self._selection_tutor_filter)
        self._settings.setValue("window/geometry", self.saveGeometry())
        self._settings.sync()
        super().closeEvent(event)

    def _assessment_registrations(self) -> tuple[AssessmentRegistration, ...]:
        return ASSESSMENT_REGISTRATIONS

    def _register_pages(self) -> None:
        locale = self._language.locale
        home_page = HomePage(self._courses, self._translator)
        home_page.course_selected.connect(self.navigate)
        home_page.assessment_selected.connect(self._open_course_assessment)

        learning_path_page = LearningPathPage(self._progress_store, locale)
        learning_path_page.destination_requested.connect(self._open_learning_destination)
        learning_path_page.objective_requested.connect(self._open_review_item)

        labs_page = ComputationalLabsPage(self._progress_store, locale)
        labs_page.mentor_requested.connect(self._show_floating_tutor)

        review_page = ReviewPage(self._progress_store, locale)
        review_page.review_requested.connect(self._open_review_item)

        glossary = GlossaryPage(locale, self._settings)
        glossary.open_module.connect(self._open_learning_destination)
        assessments_page = AssessmentsPage(
            self._progress_store,
            locale,
            settings=self._settings,
            registrations=self._assessment_registrations(),
        )
        assessments_page.mentor_requested.connect(self._show_floating_tutor)

        pages: dict[str, QWidget] = {
            RouteId.HOME.value: home_page,
            RouteId.LEARNING_PATH.value: learning_path_page,
            RouteId.LABS.value: labs_page,
            RouteId.REVIEW.value: review_page,
            RouteId.ASSESSMENTS.value: assessments_page,
            RouteId.FLASHCARDS.value: PlaceholderPage(
                ui_text(locale, UiCopyKey.FLASHCARDS_PLACEHOLDER)
            ),
            RouteId.GLOSSARY.value: glossary,
            RouteId.SETTINGS.value: OllamaSettingsPage(
                settings=self._settings,
                locale=locale,
                theme_controller=self._theme,
            ),
        }

        for course in self._courses:
            pages[course.route] = course.page_factory(locale)
            self._descriptors[course.route] = PageDescriptor(
                route=course.route,
                title=f"{course.code} — {course.title_for(locale)}",
                subtitle=course.summary_for(locale),
            )

        for route, page in pages.items():
            self._pages[route] = page
            self._stack.addWidget(page)
            if isinstance(page, ModularCoursePageProtocol):
                module_id = str(self._settings.value(f"reading/{route}/module", ""))
                restored = bool(module_id and page.select_module_by_id(module_id))
                self._watch_reader(page)
                if restored:
                    section = str(self._settings.value(f"reading/{route}/section", "0"))
                    if section in {"1", "2", "3", "4"}:
                        page.reader.select_section_index(int(section))
                selector = page.findChild(QComboBox, "courseModuleSelector")
                if selector is not None:
                    selector.currentIndexChanged.connect(
                        lambda index, course_page=page: self._watch_reader(course_page)
                    )

    def _watch_reader(self, page: ModularCoursePageProtocol) -> None:
        reader = page.reader
        if not reader.property("trackingCoverage"):
            if self._recorder is not None:
                reader.bind_progress(self._recorder)
            reader.bank_answered.connect(self._record_item)
            reader.setProperty("trackingCoverage", True)

    @Slot(str)
    def _record_item(self, item_id: str) -> None:
        self._answered.add(item_id)
        self._settings.setValue(f"practice/items/{item_id}", True)

    def _remember_location(self) -> None:
        route = route_value(self.current_route)
        course = self._modular_course_page(route)
        if course is not None:
            self._settings.setValue(f"reading/{route}/module", course.reader.module.module_id)
            self._settings.setValue(f"reading/{route}/section", course.reader.current_section_index)

    @Slot(str)
    def _open_course_assessment(self, course: str) -> None:
        for registration in self._assessment_registrations():
            if registration.course_code == course:
                self._open_learning_destination(
                    RouteId.ASSESSMENTS.value, "", -1, registration.assessment_id
                )
                return

    @Slot(str)
    def _apply_locale(self, locale_code: str) -> None:
        """Rebuild visible pages immediately while preserving study and learner state."""

        route = route_value(self.current_route)
        study_location = self._capture_study_location(route)
        self._remember_location()
        self._persist_review_session()
        self._persist_assessments()
        self._persist_labs()

        self._header.set_locale(locale_code)
        self._navigation.retranslate(self._translator)
        self._descriptors = localized_page_descriptors(self._translator)
        self._clear_pages()
        self._register_pages()
        self._set_window_title()
        self.navigate(route)
        self._restore_study_location(route, study_location)
        self._retranslate_tutor_controls()

    @Slot(str)
    def _apply_theme(self, theme_value: str) -> None:
        """Render the selected semantic palette without rebuilding page state."""

        theme = VisualTheme(theme_value)
        self.setProperty("visualTheme", theme.value)
        self.setStyleSheet(build_application_stylesheet(theme))

    def _capture_study_location(self, route: str) -> StudyLocation | None:
        page = self._modular_course_page(route)
        if page is None:
            return None
        return page.current_module_index, page.reader.current_section_index

    def _restore_study_location(
        self,
        route: str,
        state: StudyLocation | None,
    ) -> None:
        if state is None:
            return
        page = self._modular_course_page(route)
        if page is None:
            return
        module_index, section_index = state
        page.select_module(module_index)
        page.reader.select_section_index(section_index)

    def _modular_course_page(self, route: str) -> ModularCoursePageProtocol | None:
        page = self._pages.get(route)
        if isinstance(page, ModularCoursePageProtocol):
            return page
        return None

    def _persist_review_session(self) -> None:
        page = self._pages.get(RouteId.REVIEW.value)
        if isinstance(page, ReviewPage):
            page.persist_active_session()

    def _persist_assessments(self) -> None:
        page = self._pages.get(RouteId.ASSESSMENTS.value)
        if isinstance(page, AssessmentsPage):
            page.persist()

    def _persist_labs(self) -> None:
        page = self._pages.get(RouteId.LABS.value)
        if isinstance(page, ComputationalLabsPage):
            page.persist()

    def _clear_pages(self) -> None:
        self._pages.clear()
        while self._stack.count():
            page = self._stack.widget(0)
            if page is None:
                break
            self._stack.removeWidget(page)
            page.deleteLater()

    def _set_window_title(self) -> None:
        self.setWindowTitle(self._translator.text(MessageKey.APP_NAME))

    def _on_route_selected(self, selected_route: str) -> None:
        self.navigate(selected_route)

    @Slot()
    def _show_floating_tutor(self) -> None:
        self._floating_tutor.show_panel()
        position_floating_tutor(self._floating_tutor, self._tutor_launcher, self)

    def _retranslate_tutor_controls(self) -> None:
        locale = self._language.locale
        self._tutor_launcher.setText(tutor_chat_text(locale, TutorChatCopyKey.OPEN))
        self._floating_tutor.set_locale(locale)
        self._selection_tutor_filter.set_locale(locale)
        position_floating_tutor(self._floating_tutor, self._tutor_launcher, self)

    def _tutor_context(self) -> str:
        """Ground Ollama in the visible page and deterministic learning evidence."""

        route = route_value(self.current_route)
        descriptor = self._descriptors.get(route)
        parts: list[str] = []
        if descriptor is not None:
            parts.extend((descriptor.title, descriptor.subtitle))

        current_page = self._stack.currentWidget()
        if isinstance(current_page, ComputationalLabsPage):
            parts.append(current_page.mentor_context())
        elif isinstance(current_page, AssessmentsPage):
            parts.append(current_page.mentor_context())
        else:
            modular_page = self._modular_course_page(route)
            if modular_page is not None:
                reader = modular_page.reader
                parts.append(
                    build_module_mentor_context(
                        reader.module,
                        section_index=reader.current_section_index,
                        section_label=reader.current_section,
                        progress=self._progress_store,
                    )
                )
            elif current_page is not None:
                module_title = current_page.findChild(QLabel, "moduleContextTitle")
                if module_title is not None and module_title.text().strip():
                    parts.append(f"Module: {module_title.text().strip()}")
                selector = current_page.findChild(QComboBox, "courseModuleSelector")
                if selector is not None and selector.currentText().strip():
                    parts.append(f"Selected module: {selector.currentText().strip()}")
                tabs = current_page.findChild(QTabWidget, "moduleTabs")
                if tabs is not None and tabs.currentIndex() >= 0:
                    parts.append(f"Visible section: {tabs.tabText(tabs.currentIndex())}")

        return "\n\n".join(dict.fromkeys(part for part in parts if part.strip()))

    @Slot(str, str, int, str)
    def _open_learning_destination(
        self,
        route: str,
        module_id: str,
        section_index: int,
        assessment_id: str,
    ) -> None:
        """Open one stable destination emitted by the learning-path engine."""

        self.navigate(route)
        if assessment_id:
            assessments_page = self._pages.get(RouteId.ASSESSMENTS.value)
            if isinstance(assessments_page, AssessmentsPage):
                assessments_page.select_assessment(assessment_id)
            return
        if not module_id:
            return
        course_page = self._modular_course_page(route)
        if course_page is None or not course_page.select_module_by_id(module_id):
            return
        if section_index >= 0:
            course_page.reader.select_section_index(section_index)

    @Slot(str, str, str)
    def _open_review_item(
        self,
        course_code: str,
        module_id: str,
        objective_id: str,
    ) -> None:
        """Open the authored module and its assessment section for retrieval practice."""

        route = f"course/{course_code.casefold()}"
        self.navigate(route)
        page = self._modular_course_page(route)
        if page is None or not page.select_module_by_id(module_id):
            return
        page.reader.focus_objective(objective_id)

    def _stored_route(self) -> str:
        value = str(
            self._settings.value(
                "navigation/last_route",
                RouteId.HOME.value,
            )
        )
        if value in self._pages:
            return value
        return RouteId.HOME.value

    def _restore_window_state(self) -> None:
        geometry = self._settings.value("window/geometry")
        if isinstance(geometry, QByteArray):
            self.restoreGeometry(geometry)
