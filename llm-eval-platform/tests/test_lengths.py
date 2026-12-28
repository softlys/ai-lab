import pytest
from eval.metrics import accuracy, macro_f1


@pytest.mark.parametrize("score", [accuracy, macro_f1])
def test_missing_prediction(score):
    with pytest.raises(ValueError):
        score(["a", "b"], ["a"])
