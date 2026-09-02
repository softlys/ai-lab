from pydantic import BaseModel, Field


class AgentRunRequest(BaseModel):
    task: str = Field(..., min_length=3, max_length=2000)


class ToolCallTrace(BaseModel):
    tool: str
    input: dict
    result: str


class AgentRunResponse(BaseModel):
    answer: str
    trace: list[ToolCallTrace]


class CalculatorRequest(BaseModel):
    expression: str = Field(..., min_length=1, max_length=200)


class CalculatorResponse(BaseModel):
    result: float


class WeatherRequest(BaseModel):
    city: str = Field(..., min_length=1, max_length=100)


class WeatherResponse(BaseModel):
    city: str
    country: str
    temperature_c: float | None = None
    windspeed_kmh: float | None = None


class FilesListResponse(BaseModel):
    files: list[str]


class FileContentResponse(BaseModel):
    filename: str
    content: str


class HealthResponse(BaseModel):
    status: str = "ok"
