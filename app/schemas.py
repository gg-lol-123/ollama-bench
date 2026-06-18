from pydantic import BaseModel, Field
from typing import Literal


# Inference result containers

class GracefulFailure(BaseModel):
    raw_output: str
    error_message: str
    attempt_count: int
    model: str
    prompt: str


class InferenceMetrics(BaseModel):
    tokens_per_second: float
    time_to_first_token_ms: float
    total_latency_ms: float
    tokens_generated: int
    model: str


class InferenceResult(BaseModel):
    data: dict | None
    failure: GracefulFailure | None
    metrics: InferenceMetrics
    raw_output: str
    succeeded: bool


# Output schemas (what the model must return as JSON)

class StockAnalysis(BaseModel):
    ticker: str
    signal: Literal["BUY", "HOLD", "SELL"]
    confidence: float = Field(..., ge=0.0, le=1.0)
    reasoning: str


class CodeReview(BaseModel):
    has_bugs: bool
    severity: Literal["low", "medium", "high", "none"]
    issues: list[str]
    suggested_fix: str


class SummarizedText(BaseModel):
    summary: str = Field(..., max_length=500)
    key_points: list[str] = Field(..., min_length=1, max_length=5)
    sentiment: Literal["positive", "negative", "neutral"]


class ReasoningAnswer(BaseModel):
    answer: str
    reasoning_steps: list[str]
    confidence: float = Field(..., ge=0.0, le=1.0)


class CreativeOutput(BaseModel):
    content: str
    word_count: int


class FactualAnswer(BaseModel):
    answer: str
    is_certain: bool
    sources_mentioned: list[str]


# Benchmark suite prompt schema

class BenchmarkPrompt(BaseModel):
    id: str
    category: Literal["reasoning", "factual", "code", "summarization", "creative", "json_structured"]
    prompt: str
    output_schema: Literal[
        "ReasoningAnswer",
        "FactualAnswer",
        "CodeReview",
        "SummarizedText",
        "CreativeOutput",
        "StockAnalysis",
    ]


# Comparison study result

class ModelComparisonResult(BaseModel):
    model: str
    prompt_id: str
    category: str
    succeeded: bool
    metrics: InferenceMetrics
    raw_output: str
    failure_reason: str | None


# Temperature experiment result

class TemperatureResult(BaseModel):
    model: str
    prompt_id: str
    temperature: float
    raw_output: str
    metrics: InferenceMetrics
    succeeded: bool

# Chat Assistant Schemas

class ChatRequest(BaseModel):
    message: str
    model: str = "llama3.2:latest"
    temperature: float = 0.3


class ChatResponse(BaseModel):
    response: str
    model: str
    tokens_generated: int
    latency_ms: float

