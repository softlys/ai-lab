from unittest.mock import patch

import pytest

from eval.dataset import load_dataset
from eval.llm_runner import RunResult
from eval.metrics import accuracy, estimate_cost_usd, macro_f1
from eval.runner import RunConfig, run_evaluation


def test_accuracy_perfect():
    assert accuracy(["a", "b", "c"], ["a", "b", "c"]) == 1.0


def test_accuracy_partial():
    assert accuracy(["a", "b", "c", "d"], ["a", "x", "c", "x"]) == 0.5


def test_accuracy_empty():
    assert accuracy([], []) == 0.0


def test_macro_f1_perfect():
    assert macro_f1(["spam", "support", "spam"], ["spam", "support", "spam"]) == 1.0


def test_macro_f1_partial_is_between_zero_and_one():
    score = macro_f1(["spam", "support", "sales"], ["spam", "spam", "sales"])
    assert 0.0 < score < 1.0


def test_estimate_cost_known_model():
    cost = estimate_cost_usd("claude-haiku-4-5-20251001", input_tokens=1_000_000, output_tokens=1_000_000)
    assert cost == pytest.approx(1.0 + 5.0)


def test_estimate_cost_unknown_model_uses_default():
    cost = estimate_cost_usd("some-unknown-model", input_tokens=1_000_000, output_tokens=0)
    assert cost > 0


def test_load_dataset(tmp_path):
    dataset_file = tmp_path / "data.jsonl"
    dataset_file.write_text(
        '{"text": "hello", "true_label": "support"}\n{"text": "buy now", "true_label": "spam"}\n',
        encoding="utf-8",
    )
    examples = load_dataset(dataset_file)
    assert len(examples) == 2
    assert examples[0].text == "hello"
    assert examples[0].true_label == "support"


def test_load_dataset_rejects_missing_fields(tmp_path):
    dataset_file = tmp_path / "bad.jsonl"
    dataset_file.write_text('{"text": "hello"}\n', encoding="utf-8")
    with pytest.raises(ValueError):
        load_dataset(dataset_file)


@patch("eval.runner.classify_single")
def test_run_evaluation_with_mocked_llm(mock_classify):
    from eval.dataset import Example

    mock_classify.return_value = RunResult(
        predicted_label="spam", latency_seconds=0.1, input_tokens=50, output_tokens=2
    )

    examples = [Example(text="buy now", true_label="spam")]
    configs = [RunConfig(name="test-run", model="claude-haiku-4-5-20251001", system_prompt="classify")]

    summary_df, details_df = run_evaluation(examples, configs)

    assert summary_df.loc[0, "accuracy"] == 1.0
    assert summary_df.loc[0, "examples_count"] == 1
    assert len(details_df) == 1
