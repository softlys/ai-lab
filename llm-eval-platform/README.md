# LLM Evaluation

[Русская документация](README.ru.md) · [Collection](../README.md)

Run several model and prompt configurations against the same labeled examples. Compare accuracy and F1 alongside latency and cost. The sample dataset illustrates the workflow and is too small to predict production accuracy.

## Local setup

Run these commands from this project folder with Python 3.12. On Windows activate the environment with `.venv\Scripts\Activate.ps1`.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt pytest
python -m pytest -q
```

## Try it

Set `ANTHROPIC_API_KEY` in your shell for live model calls. Requests may incur charges. Use synthetic data for examples.

```bash
python run_eval.py --dataset datasets/sample_classification.jsonl --config eval_config.json --output-dir results
```

[Browse the tests](tests/) · [CI results](https://github.com/softlys/ai-lab/actions/workflows/ci.yml)
