import logging

from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse

from app.agent import AgentUnavailableError, run_agent
from app.schemas import (
    AgentRunRequest,
    AgentRunResponse,
    CalculatorRequest,
    CalculatorResponse,
    FileContentResponse,
    FilesListResponse,
    HealthResponse,
    WeatherRequest,
    WeatherResponse,
)
from app.tools.calculator import CalculatorError, calculate
from app.tools.files import FileToolError, list_files, read_file
from app.tools.weather import WeatherError, get_weather

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="Tool-Calling AI Agent",
    description=(
        "Ставишь задачу — LLM сама решает, какой инструмент вызвать (калькулятор, погода, "
        "файлы), и собирает итоговый ответ. Каждый инструмент также доступен отдельно, "
        "без LLM, для независимой проверки."
    ),
    version="1.0.0",
)


@app.get("/", include_in_schema=False)
def root() -> RedirectResponse:
    return RedirectResponse(url="/docs")


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.post("/agent/run", response_model=AgentRunResponse)
def agent_run(request: AgentRunRequest) -> AgentRunResponse:
    try:
        result = run_agent(request.task)
    except AgentUnavailableError as e:
        raise HTTPException(status_code=503, detail=f"Агент недоступен: {e}") from e
    return AgentRunResponse(**result)


# Отдельные эндпоинты для каждого инструмента — не требуют LLM и API-ключа,
# позволяют проверить логику инструментов независимо от агента.


@app.post("/tools/calculator", response_model=CalculatorResponse)
def tool_calculator(request: CalculatorRequest) -> CalculatorResponse:
    try:
        return CalculatorResponse(result=calculate(request.expression))
    except CalculatorError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e


@app.post("/tools/weather", response_model=WeatherResponse)
def tool_weather(request: WeatherRequest) -> WeatherResponse:
    try:
        data = get_weather(request.city)
    except WeatherError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e
    return WeatherResponse(**data)


@app.get("/tools/files", response_model=FilesListResponse)
def tool_list_files() -> FilesListResponse:
    return FilesListResponse(files=list_files())


@app.get("/tools/files/{filename}", response_model=FileContentResponse)
def tool_read_file(filename: str) -> FileContentResponse:
    try:
        content = read_file(filename)
    except FileToolError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    return FileContentResponse(filename=filename, content=content)
