# LLM Request Classifier

[Русская документация](README.ru.md) · [Collection](../README.md)

The response includes a category, priority and draft reply. A provider outage returns HTTP 503. An invalid model response returns 502. Clients can use this distinction to decide whether to retry.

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

Start the API with `uvicorn app.main:app --reload`. Open [the interactive API docs](http://127.0.0.1:8000/docs), choose **Try it out** and submit this example.

```text
POST /classify with {"text":"My invoice was charged twice."}
```

[Browse the tests](tests/) · [CI results](https://github.com/softlys/ai-lab/actions/workflows/ci.yml)
