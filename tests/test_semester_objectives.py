"""Audit the entire authored bank and actual Qt → SQLite → review path."""

from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication, QComboBox, QPushButton

from computational_biomedicine_study_hub.content.bank_links import (
    bank_links_for_module,
    linked_supplements,
)
from computational_biomedicine_study_hub.content.python_bank_links import PYTHON_COVERAGE_ONLY
from computational_biomedicine_study_hub.i18n import AppLocale
from computational_biomedicine_study_hub.learning.adaptive_review import (
    AdaptiveReviewSession,
    authored_review_candidates,
)
from computational_biomedicine_study_hub.learning.module_catalog import (
    modules_for_locale,
    question_bank,
)
from computational_biomedicine_study_hub.learning.progress import ConfidenceLevel
from computational_biomedicine_study_hub.learning.review_catalog import authored_objective_catalog
from computational_biomedicine_study_hub.storage import SQLiteProgressStore
from computational_biomedicine_study_hub.ui.ai_feature_window import MainWindow
from computational_biomedicine_study_hub.ui.pages.learning_path_page import LearningPathPage
from computational_biomedicine_study_hub.ui.pages.module_reader_page import ModuleReaderPage
from computational_biomedicine_study_hub.ui.routes import RouteId
from computational_biomedicine_study_hub.ui.widgets import ObjectiveAssessmentWidget


@pytest.mark.parametrize("locale", tuple(AppLocale))
def test_no_stranded_objectives_or_unaccounted_questions(locale: AppLocale) -> None:
    descriptors = authored_objective_catalog(locale)
    catalog = authored_review_candidates(locale)
    assert len(descriptors) == 292
    assert catalog.keys() == descriptors.keys()
    assert all(len(items) >= 2 for items in catalog.values())
    bank_ids: set[str] = set()
    linked: set[str] = set()
    supplements: set[str] = set()
    for module in modules_for_locale(locale):
        links = bank_links_for_module(module.module_id)
        assert links is not None
        bank = question_bank(module.module_id, module.course_code, locale)
        extra = linked_supplements(module, locale)
        for item in (*bank, *extra):
            target = supplements if item in extra else bank_ids
            assert item.item_id not in target
            target.add(item.item_id)
            assert len(item.correct_option_ids) == 1
            assert item.correct_option_ids[0] in item.option_ids
            assert item.prompt.strip() and item.explanation.strip()
            for objective in links.objectives_for(item.item_id):
                key = (module.course_code, module.module_id, objective)
                assert any(c.item == item for c in catalog[key])
                linked.add(item.item_id)
        assert set(links.activity_ids) <= {item.item_id for item in (*bank, *extra)}
    assert len(bank_ids) == 940
    assert len(supplements) == 39 + 54
    assert (bank_ids | supplements) - linked == PYTHON_COVERAGE_ONLY
    assert len(linked) == 1023


def test_all_courses_route_to_actual_evidence_and_due_reviews(
    qapp: QApplication,
    tmp_path: Path,
) -> None:
    settings = QSettings(str(tmp_path / "test.ini"), QSettings.Format.IniFormat)
    db = tmp_path / "progress.sqlite3"
    with SQLiteProgressStore(db) as store:
        window = MainWindow(settings=settings, progress_store=store)
        try:
            window.navigate(RouteId.LEARNING_PATH)
            path = window.findChild(LearningPathPage)
            assert path is not None
            buttons = path.findChildren(QPushButton, "practiseObjective")
            assert len(buttons) == 4
            for button, rec in zip(buttons, path.snapshot.course_recommendations, strict=True):
                button.click()
                page = window._modular_course_page(f"course/{rec.course_code.lower()}")
                assert page is not None
                reader = page.reader
                assert reader.module.module_id == rec.module_id
                selector = reader.findChild(QComboBox, "assessmentObjective")
                assert selector is not None and selector.currentData() == rec.objective_ids[0]
                _submit_wrong(reader)
            assert len(store.list_errors()) == 4
            for code, number in (("dm857", 13), ("dm847", 10), ("bmb830", 12), ("bmb831", 9)):
                module = f"{code}.m{number:02}"
                objective = f"m{number:02}.bg.o1"
                window._open_review_item(code.upper(), module, objective)
                pg = window._modular_course_page(f"course/{code}")
                assert pg is not None
                _submit_wrong(pg.reader)
                assert store.get_mastery(objective, course_code=code.upper(), module_id=module)
            assert len(store.list_errors()) == 8
        finally:
            window.close()
    with SQLiteProgressStore(db) as reopened:
        due = reopened.due_reviews(datetime.now(UTC) + timedelta(days=2))
        assert {item.course_code for item in due} == {"DM847", "DM857", "BMB830", "BMB831"}
        for locale in AppLocale:
            session = AdaptiveReviewSession(due, locale=locale)
            assert session.can_start and not session.unsupported_keys
        # The restored assessment tab must be bound before lazy tab construction.
        restored = MainWindow(settings=settings, progress_store=reopened)
        try:
            pg = restored._modular_course_page("course/bmb831")
            assert pg is not None and pg.reader.current_section_index == 4
            _submit_wrong(pg.reader)
            assert len(reopened.list_errors()) == 9
        finally:
            restored.close()


def _submit_wrong(reader: ModuleReaderPage) -> None:
    widget = reader.findChild(ObjectiveAssessmentWidget)
    assert widget is not None
    card = widget.question_cards[0]
    module = reader.module
    bank = question_bank(module.module_id, module.course_code, AppLocale.SPANISH_SPAIN)
    item = next(
        i
        for i in (*bank, *linked_supplements(module, AppLocale.SPANISH_SPAIN))
        if i.item_id == card.item_id
    )
    wrong = next(i for i in item.option_ids if i not in item.correct_option_ids)
    assert card.choose_option(wrong)
    card.choose_confidence(ConfidenceLevel.HIGH)
    card.check_answer()
    assert card.is_answered
