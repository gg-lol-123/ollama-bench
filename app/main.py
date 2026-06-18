from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.benchmarker import BenchmarkRunner
from app.comparator import ModelComparator
from app.inference import OllamaInferenceClient

from app.schemas import (
    ReasoningAnswer,
    FactualAnswer,
    CodeReview,
    SummarizedText,
    CreativeOutput,
    StockAnalysis,
    ChatRequest,
    ChatResponse,
)

app = FastAPI(
    title="Ollama Bench",
    description="Local LLM Benchmarking & Comparison Framework",
    version="1.0.0",
)

inference_client = OllamaInferenceClient()
benchmark_runner = BenchmarkRunner()
model_comparator = ModelComparator()


SCHEMA_MAP = {
    "ReasoningAnswer": ReasoningAnswer,
    "FactualAnswer": FactualAnswer,
    "CodeReview": CodeReview,
    "SummarizedText": SummarizedText,
    "CreativeOutput": CreativeOutput,
    "StockAnalysis": StockAnalysis,
}


# Request Models

class GenerateRequest(BaseModel):
    prompt: str
    model: str = "llama3.2:latest"
    schema: Literal[
        "ReasoningAnswer",
        "FactualAnswer",
        "CodeReview",
        "SummarizedText",
        "CreativeOutput",
        "StockAnalysis",
    ]
    temperature: float = 0.3


class BenchmarkRequest(BaseModel):
    prompt: str
    model: str = "llama3.2:latest"
    schema: Literal[
        "ReasoningAnswer",
        "FactualAnswer",
        "CodeReview",
        "SummarizedText",
        "CreativeOutput",
        "StockAnalysis",
    ]
    runs: int = 5
    temperature: float = 0.3


# Routes

@app.get("/")
async def root():
    return {
        "service": "ollama-bench",
        "status": "running",
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
    }


@app.post("/generate")
async def generate(request: GenerateRequest):

    schema = SCHEMA_MAP[request.schema]

    result = await inference_client.generate(
        prompt=request.prompt,
        model=request.model,
        schema=schema,
        temperature=request.temperature,
    )

    return result


@app.post("/benchmark")
async def benchmark(request: BenchmarkRequest):

    schema = SCHEMA_MAP[request.schema]

    results = await benchmark_runner.benchmark_prompt(
        prompt=request.prompt,
        model=request.model,
        schema=schema,
        runs=request.runs,
        temperature=request.temperature,
    )

    return results


@app.post(
    "/chat",
    response_model=ChatResponse,
)
async def chat(
    request: ChatRequest,
):
    result = await inference_client.chat(
        message=request.message,
        model=request.model,
        temperature=request.temperature,
    )

    return ChatResponse(**result)


@app.post("/compare")
async def compare():

    results = await model_comparator.run_comparison()

    model_comparator.save_results(
        results,
        "reports/comparison_results.json",
    )

    return results


@app.get("/schemas")
async def available_schemas():

    return {
        "available_schemas": list(
            SCHEMA_MAP.keys()
        )
    }


@app.get("/models")
async def available_models():

    return {
        "models": [
            "phi3:latest",
            "llama3.2:latest",
            "qwen2.5:3b",
        ]
    }