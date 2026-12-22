"""Check the learner-facing R labs, including the displayed answer keys."""

import pytest

from computational_biomedicine_study_hub.content.bmb831 import LOCALIZED_BUNDLES, MODULES
from computational_biomedicine_study_hub.i18n import AppLocale
from computational_biomedicine_study_hub.learning.r_execution import (
    RExecutionRequest,
    RSubprocessRunner,
    find_rscript,
)


def test_labs_share_code_and_answers_across_languages() -> None:
    for bundle in LOCALIZED_BUNDLES:
        labs = bundle.materialize(AppLocale.ENGLISH).module.worked_examples
        for locale in AppLocale:
            other = bundle.materialize(locale).module.worked_examples
            for a, b in zip(labs, other, strict=True):
                assert (a.example_id, a.code, a.expected_output) == (
                    b.example_id,
                    b.code,
                    b.expected_output,
                )


@pytest.mark.skipif(find_rscript() is None, reason="Rscript unavailable")
def test_bmb831_r_answer_keys() -> None:
    runner = RSubprocessRunner()
    for module in MODULES:
        for lab in module.worked_examples:
            result = runner.run(RExecutionRequest(lab.code, lab.expected_output))
            assert result.output_matches, (lab.example_id, result)
