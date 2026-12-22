"""Integration checks for programming cases and deterministic feedback."""

from computational_biomedicine_study_hub.content.dm857 import LOCALIZED_BUNDLES
from computational_biomedicine_study_hub.content.python_challenges import python_challenge_for
from computational_biomedicine_study_hub.i18n import AppLocale
from computational_biomedicine_study_hub.learning.python_challenge import PythonChallengeEvaluator
from computational_biomedicine_study_hub.learning.python_execution import (
    PythonExecutionRequest,
    PythonSubprocessRunner,
    can_execute_python,
)

_SOLUTIONS = {
    "m04.p02": ("def square(value):", "value ** 2", "abs(value) * 3"),
    "m05.p04": ("def count_hyphens(text):", "text.count('-')", "2"),
    "m06.p04": ("def clone(values):", "values.copy()", "[x.copy() if isinstance(x, list) else x for x in values]"),
    "m06.p07": ("def indexed(values):", "list(enumerate(values))",
                "[(values.index(v), v) for v in values]"),
    "m10.p04": ("def count_leaves(node):",
                "sum(count_leaves(c) for c in node.get('children', [])) or 1",
                "len(node.get('children', [])) or 1"),
}


def test_transfer_examples_and_local_labels() -> None:
    runner = PythonSubprocessRunner()
    for locale in AppLocale:
        ids = set()
        for bundle in LOCALIZED_BUNDLES:
            for item in bundle.materialize(locale).module.worked_examples:
                assert (" · " in item.problem[:20]) == (not can_execute_python(item.code))
                if ".project." in item.example_id:
                    ids.add(item.example_id)
                    result = runner.run(PythonExecutionRequest(item.code, item.expected_output))
                    assert result.output_matches, (item.example_id, result)
        assert len(ids) == 6


def test_challenges_match_real_starters_and_reject_plausible_bugs() -> None:
    evaluator = PythonChallengeEvaluator()
    for locale in AppLocale:
        seen = set()
        for bundle in LOCALIZED_BUNDLES:
            module = bundle.materialize(locale).module
            for task in module.practice_exercises:
                if task.exercise_id not in _SOLUTIONS:
                    continue
                seen.add(task.exercise_id)
                challenge = python_challenge_for(task.exercise_id, task.starter_code, locale)
                assert challenge is not None
                assert challenge.module_id == module.module_id
                assert set(challenge.objective_ids) <= {o.objective_id for o in module.objectives}
                header, good, bug = _SOLUTIONS[task.exercise_id]
                assert evaluator.evaluate(header + "\n    return " + good, challenge).all_passed
                result = evaluator.evaluate(header + "\n    return " + bug, challenge)
                assert all(case.passed for case in result.visible_results)
                assert result.hidden_passed < result.hidden_total
        assert seen == set(_SOLUTIONS)
