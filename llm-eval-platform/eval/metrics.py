from eval.config import DEFAULT_PRICING, PRICING_PER_MILLION_TOKENS


def accuracy(y_true: list[str], y_pred: list[str]) -> float:
    if len(y_true) != len(y_pred):
        raise ValueError("Expected a prediction per sample")
    if not y_true:
        return 0.0
    correct = sum(1 for t, p in zip(y_true, y_pred) if t == p)
    return correct / len(y_true)


def _precision_recall_f1_for_label(y_true: list[str], y_pred: list[str], label: str) -> tuple[float, float, float]:
    tp = sum(1 for t, p in zip(y_true, y_pred) if t == label and p == label)
    fp = sum(1 for t, p in zip(y_true, y_pred) if t != label and p == label)
    fn = sum(1 for t, p in zip(y_true, y_pred) if t == label and p != label)

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0
    return precision, recall, f1


def macro_f1(y_true: list[str], y_pred: list[str]) -> float:
    if len(y_true) != len(y_pred):
        raise ValueError("Expected a prediction per sample")
    labels = sorted(set(y_true) | set(y_pred))
    if not labels:
        return 0.0
    f1_scores = [_precision_recall_f1_for_label(y_true, y_pred, label)[2] for label in labels]
    return sum(f1_scores) / len(f1_scores)


def estimate_cost_usd(model: str, input_tokens: int, output_tokens: int) -> float:
    pricing = PRICING_PER_MILLION_TOKENS.get(model, DEFAULT_PRICING)
    return (input_tokens / 1_000_000) * pricing["input"] + (output_tokens / 1_000_000) * pricing["output"]
