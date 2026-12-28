# Document Q&A

[Русская документация](README.ru.md) · [Collection](../README.md)

The service splits documents into searchable chunks and uses Chroma to find matching passages. Without an Anthropic key you can inspect retrieved text. The first run may download an embedding model.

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
POST /upload with a PDF or TXT file in the file field
POST /ask with {"question":"How long is the return period?"}
```

[Browse the tests](tests/) · [CI results](https://github.com/softlys/ai-lab/actions/workflows/ci.yml)
