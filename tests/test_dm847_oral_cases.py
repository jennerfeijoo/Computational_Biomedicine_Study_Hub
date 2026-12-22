"""Check the formative oral cases against the live trilingual catalog."""

from computational_biomedicine_study_hub.content.dm847 import LOCALIZED_BUNDLES
from computational_biomedicine_study_hub.i18n import AppLocale


def test_oral_cases_are_localized_retrievable_and_separate_from_grading() -> None:
    expected = {
        "m01.oral-drift", "m03.oral-gwas", "m04.oral-blast", "m08.oral-discovery",
        "m09.oral-inference", "m09.oral-ranked", "m10.oral-cells", "m10.oral-classifiers",
    }
    prompts: dict[str, set[str]] = {key: set() for key in expected}
    for locale in AppLocale:
        seen: set[str] = set()
        for localized in LOCALIZED_BUNDLES:
            bundle = localized.materialize(locale)
            module = bundle.module
            documents = module.tutor_documents()
            assert expected.isdisjoint(item.item_id for item in bundle.objective_question_bank)
            for exercise in module.practice_exercises:
                key = exercise.exercise_id
                if key not in expected:
                    continue
                assert key not in seen
                seen.add(key)
                prompts[key].add(exercise.prompt)
                assert exercise.hints and exercise.solution and exercise.explanation
                assert any(exercise.prompt in doc.text for doc in documents)
                topic_id = key.split(".oral-")[1]
                assert any(doc.document_id.endswith(f".concept.{topic_id}") for doc in documents)
        assert seen == expected
    assert all(len(translations) == 3 for translations in prompts.values())
