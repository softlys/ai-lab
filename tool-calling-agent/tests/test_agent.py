from unittest.mock import patch

from fastapi.testclient import TestClient

from app.agent import AgentUnavailableError
from app.main import app
from app.tools.calculator import CalculatorError, calculate

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200


def test_calculator_direct():
    assert calculate("(2 + 3) * 4") == 20
    assert calculate("10 / 2") == 5


def test_calculator_rejects_invalid_syntax():
    try:
        calculate("__import__('os').system('echo hi')")
        assert False, "должно было выбросить CalculatorError"
    except CalculatorError:
        pass


def test_tool_calculator_endpoint():
    response = client.post("/tools/calculator", json={"expression": "2 ** 10"})
    assert response.status_code == 200
    assert response.json()["result"] == 1024


def test_tool_calculator_endpoint_invalid_expression():
    response = client.post("/tools/calculator", json={"expression": "1 / 0"})
    assert response.status_code == 422


def test_tool_list_and_read_files():
    files_response = client.get("/tools/files")
    assert files_response.status_code == 200
    assert "notes.txt" in files_response.json()["files"]

    content_response = client.get("/tools/files/notes.txt")
    assert content_response.status_code == 200
    assert "Дедлайн" in content_response.json()["content"]


def test_tool_read_file_not_found():
    response = client.get("/tools/files/does_not_exist.txt")
    assert response.status_code == 404


def test_tool_read_file_blocks_path_traversal():
    response = client.get("/tools/files/..%2F..%2Fsecret.txt")
    assert response.status_code in (404, 400)


@patch("app.main.get_weather", return_value={
    "city": "Москва", "country": "Россия", "temperature_c": 5.0, "windspeed_kmh": 10.0
})
def test_tool_weather_endpoint(mock_weather):
    response = client.post("/tools/weather", json={"city": "Москва"})
    assert response.status_code == 200
    assert response.json()["city"] == "Москва"


@patch(
    "app.main.run_agent",
    return_value={
        "answer": "В Москве сейчас 5°C.",
        "trace": [{"tool": "get_weather", "input": {"city": "Москва"}, "result": "{}"}],
    },
)
def test_agent_run_success(mock_run):
    response = client.post("/agent/run", json={"task": "Какая погода в Москве?"})
    assert response.status_code == 200
    body = response.json()
    assert body["answer"] == "В Москве сейчас 5°C."
    assert body["trace"][0]["tool"] == "get_weather"


@patch("app.main.run_agent", side_effect=AgentUnavailableError("нет ключа"))
def test_agent_run_unavailable_returns_503(mock_run):
    response = client.post("/agent/run", json={"task": "Сколько будет 2+2?"})
    assert response.status_code == 503


def test_missing_tool_arguments():
    import json
    from app.agent import _execute_tool

    assert "Invalid" in json.loads(_execute_tool("read_file", {}))["error"]
