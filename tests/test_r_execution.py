"""Policy and adapter tests for optional local R execution."""

from __future__ import annotations

import pytest

from computational_biomedicine_study_hub.content import bmb830, bmb831
from computational_biomedicine_study_hub.i18n import AppLocale
from computational_biomedicine_study_hub.learning.python_execution import ExecutionStatus
from computational_biomedicine_study_hub.learning.r_execution import (
    RExecutionRequest,
    RPolicyError,
    RSubprocessRunner,
    can_execute_r,
    find_rscript,
    validate_r_source,
)


def test_r_policy_accepts_short_base_r_analysis() -> None:
    source = "x <- c(1, 2, 3)\ncat(sprintf('mean=%.1f\\n', mean(x)))\n"

    validate_r_source(source)

    assert can_execute_r(source)


@pytest.mark.parametrize(
    "source",
    (
        "system('whoami')",
        "readLines('/tmp/data.txt')",
        "read.csv('data.csv')",
        "write.table(x, 'data.csv')",
        "cat(x, file = 'data.csv')",
        "requireNamespace('stats')",
        "library(stats)",
        "stats::median(c(1, 2, 3))",
        "eval(parse(text = '1 + 1'))",
        ".Call('native_symbol')",
        "`system`('whoami')",
    ),
)
def test_r_policy_rejects_external_or_dynamic_capabilities(source: str) -> None:
    with pytest.raises(RPolicyError):
        validate_r_source(source)

    assert not can_execute_r(source)


def test_r_policy_ignores_blocked_words_inside_comments_and_strings() -> None:
    source = "# system('ignored')\nlabel <- \"readLines('/tmp/file')\"\ncat(label)\n"

    validate_r_source(source)


def test_missing_rscript_returns_a_normalized_runtime_error() -> None:
    runner = RSubprocessRunner(executable="/definitely/missing/Rscript")

    result = runner.run(RExecutionRequest("cat('ok')", expected_output="ok"))

    assert result.status is ExecutionStatus.RUNTIME_ERROR
    assert result.stdout == ""
    assert "Unable to start Rscript" in result.stderr
    assert result.output_matches is False


def test_r_request_rejects_invalid_execution_limits() -> None:
    with pytest.raises(ValueError):
        RExecutionRequest("cat('x')", timeout_seconds=0.01)
    with pytest.raises(ValueError):
        RExecutionRequest("cat('x')", output_limit=100)


@pytest.fixture(scope="module")
def r_runner() -> RSubprocessRunner:
    if not find_rscript():
        pytest.skip("Optional R installation is unavailable")
    return RSubprocessRunner()


def test_real_r_keeps_unicode_and_distinguishes_errors(r_runner: RSubprocessRunner) -> None:
    target = "μ ≤ β · precisión ø"
    success = r_runner.run(RExecutionRequest(f"cat('{target}')", target))
    assert success.status is ExecutionStatus.PASSED, success
    assert success.output_matches
    failed = r_runner.run(RExecutionRequest("stop('Falta β')", ""))
    assert failed.status is ExecutionStatus.RUNTIME_ERROR
    assert "Falta β" in failed.stderr
    assert failed.output_matches is False


def test_real_r_caps_combined_output_in_characters(r_runner: RSubprocessRunner) -> None:
    target = "δ" * 256
    exact = r_runner.run(RExecutionRequest('cat(strrep("δ",256))', target, output_limit=256))
    assert exact.status is ExecutionStatus.PASSED, exact
    huge = r_runner.run(
        RExecutionRequest('for (i in 1:1000) cat(strrep("δ",1000))', target, output_limit=256)
    )
    assert huge.status is ExecutionStatus.OUTPUT_LIMIT
    assert huge.stdout == target
    assert huge.output_matches is False
    both = r_runner.run(
        RExecutionRequest('cat(strrep("a",170)); message(strrep("b",170))', output_limit=256)
    )
    assert both.status is ExecutionStatus.OUTPUT_LIMIT
    assert len(both.stdout) + len(both.stderr) == 256


def test_real_r_stops_at_timeout(r_runner: RSubprocessRunner) -> None:
    # Finite computation even if the OS launcher fails to terminate the child.
    code = "start <- Sys.time(); while(as.numeric(difftime(Sys.time(),start,units='secs'))<3) {}"
    result = r_runner.run(RExecutionRequest(code, "", timeout_seconds=0.5))
    assert result.status is ExecutionStatus.TIMED_OUT
    assert result.output_matches is False
    assert result.duration_ms < 2500


def test_real_r_runs_every_distinct_translated_lab(r_runner: RSubprocessRunner) -> None:
    checked: set[tuple[str, str]] = set()
    for bundle in (*bmb830.LOCALIZED_BUNDLES, *bmb831.LOCALIZED_BUNDLES):
        for locale in AppLocale:
            module = bundle.materialize(locale).module
            for lab in module.worked_examples:
                pair = lab.code, lab.expected_output
                if pair in checked:
                    continue
                result = r_runner.run(RExecutionRequest(*pair))
                assert result.status is ExecutionStatus.PASSED, (
                    module.module_id,
                    locale,
                    lab.example_id,
                    result,
                )
                checked.add(pair)
