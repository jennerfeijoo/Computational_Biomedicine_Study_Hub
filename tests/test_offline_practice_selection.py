"""Local mixed practice must respect the request and a learner's actual answers."""

from dataclasses import replace
from pathlib import Path

import pytest

from computational_biomedicine_study_hub.i18n import AppLocale
from computational_biomedicine_study_hub.learning.module_catalog import modules_for_course
from computational_biomedicine_study_hub.learning.smart_assessment_service import (
    SmartAssessmentService,
)
from computational_biomedicine_study_hub.storage.ai_learning_store import (
    AILearningStore,
    GeneratedQuestion,
)

EN = AppLocale.ENGLISH
ES = AppLocale.SPANISH_SPAIN
DA = AppLocale.DANISH_DENMARK


def _record(store: AILearningStore, q: GeneratedQuestion, correct: bool) -> None:
    store.record_question_attempt(
        question_id=q.question_id,
        course_code=q.course_code,
        module_id=q.module_id,
        is_correct=correct,
        user_answer=q.correct_answer if correct else "wrong",
        feedback=q.rationale,
    )


@pytest.mark.parametrize("count,expected", [(1, 1), (10, 10), (49, 49), (1000, 50)])
def test_requested_size_and_uneven_banks(count: int, expected: int) -> None:
    first, _, third = modules_for_course("DM857", EN)[:3]  # 20 and 30 questions.
    with AILearningStore(":memory:") as store:
        service = SmartAssessmentService(store)
        sample = service.practice_bank((first, third, first), EN, count=count)
        assert len(sample) == len({q.question_id for q in sample}) == expected
        if expected >= 2:
            assert {q.module_id for q in sample} == {first.module_id, third.module_id}
        assert store.module_performance("DM857") == {}


def test_default_keeps_every_module_but_explicit_small_requests_are_exact() -> None:
    modules = modules_for_course("DM857", EN)
    with AILearningStore(":memory:") as store:
        service = SmartAssessmentService(store)
        default = service.practice_bank(modules, EN)
        assert {q.module_id for q in default} == {m.module_id for m in modules}
        assert len(default) == len(modules)
        assert len(service.practice_bank(modules, EN, count=10)) == 10
        assert len(service.practice_bank(modules[:2], EN)) == 10
        with pytest.raises(ValueError):
            service.practice_bank((), EN)
        with pytest.raises(ValueError):
            service.practice_bank(modules, EN, count=0)
        with pytest.raises(ValueError):
            service.practice_bank((modules[0], modules_for_course("DM847", EN)[0]), EN)


def test_last_attempt_across_languages_prioritises_errors_then_unseen(tmp_path: Path) -> None:
    path = tmp_path / "practice.sqlite3"
    modules = modules_for_course("BMB830", ES)[:2]
    with AILearningStore(path) as store:
        sample = SmartAssessmentService(store).practice_bank(modules, ES, count=32)
        wrong, unseen = set(), set()
        for module in modules:
            group = [q for q in sample if q.module_id == module.module_id]
            wrong.add(group[0].question_id.split(":", 2)[2])
            unseen.add(group[1].question_id.split(":", 2)[2])
            _record(store, group[0], True)
            _record(store, group[0], False)
            for q in group[2:]:
                _record(store, q, True)
            # A generated item with the same prompt and module is a separate activity.
            generated = replace(group[-1], question_id=f"ai-{module.module_id}")
            store.save_generated_questions((generated,))
            _record(store, generated, False)
        assert len(store.latest_practice_results("BMB830")) == 30
        assert store.latest_practice_results("BMB831") == {}

    with AILearningStore(path) as store:
        service = SmartAssessmentService(store)
        retry = service.practice_bank(modules, EN, count=2)
        assert {q.question_id for q in retry} == {f"practice:{EN.value}:{i}" for i in wrong}
        mixed = service.practice_bank(modules, EN, count=4)
        assert {q.question_id.split(":", 2)[2] for q in mixed} == wrong | unseen
        for q in retry:
            _record(store, q, True)
        next_round = service.practice_bank(modules, DA, count=2)
        assert {q.question_id for q in next_round} == {f"practice:{DA.value}:{i}" for i in unseen}
        assert store.session_questions([q.question_id for q in next_round], "BMB830") == next_round


def test_short_session_prefers_an_unresolved_error_to_an_untouched_module() -> None:
    modules = modules_for_course("DM847", EN)
    with AILearningStore(":memory:") as store:
        service = SmartAssessmentService(store)
        (question,) = service.practice_bank(modules[-1:], EN, count=1)
        _record(store, question, False)
        (retry,) = service.practice_bank(modules, EN, count=1)
        assert retry.question_id == question.question_id
        assert store.latest_practice_results("DM847") == {
            question.question_id.split(":", 2)[2]: False
        }
