import json
import subprocess
from pathlib import Path
from statistics import mean
from typing import Type

from app.config import settings
from app.inference import OllamaInferenceClient
from app.schemas import (
    BenchmarkPrompt,
    ModelComparisonResult,
)

# Import all schemas
from app.schemas import (
    ReasoningAnswer,
    FactualAnswer,
    CodeReview,
    SummarizedText,
    CreativeOutput,
    StockAnalysis,
)


SCHEMA_MAP = {
    "ReasoningAnswer": ReasoningAnswer,
    "FactualAnswer": FactualAnswer,
    "CodeReview": CodeReview,
    "SummarizedText": SummarizedText,
    "CreativeOutput": CreativeOutput,
    "StockAnalysis": StockAnalysis,
}


class ModelComparator:
    def __init__(self) -> None:
        self.client = OllamaInferenceClient()

    async def run_comparison(
        self,
        benchmark_file: str = "prompts/benchmark_suite.json",
    ) -> dict:

        prompts = self._load_prompts(benchmark_file)

        all_results = []

        for model in settings.comparison_models:

            print(f"\nRunning model: {model}")

            for benchmark_prompt in prompts:

                schema = SCHEMA_MAP[
                    benchmark_prompt.output_schema
                ]

                result = await self.client.generate(
                    prompt=benchmark_prompt.prompt,
                    model=model,
                    schema=schema,
                )

                comparison_result = ModelComparisonResult(
                    model=model,
                    prompt_id=benchmark_prompt.id,
                    category=benchmark_prompt.category,
                    succeeded=result.succeeded,
                    metrics=result.metrics,
                    raw_output=result.raw_output,
                    failure_reason=(
                        None
                        if result.succeeded
                        else result.failure.error_message
                    ),
                )

                all_results.append(comparison_result)

        return self._aggregate_results(all_results)

    def _load_prompts(
        self,
        benchmark_file: str,
    ) -> list[BenchmarkPrompt]:

        with open(
            benchmark_file,
            "r",
            encoding="utf-8",
        ) as f:

            raw = json.load(f)

        return [
            BenchmarkPrompt.model_validate(item)
            for item in raw
        ]

    def _aggregate_results(
        self,
        results: list[ModelComparisonResult],
    ) -> dict:

        summary = {}

        for model in settings.comparison_models:

            model_results = [
                r
                for r in results
                if r.model == model
            ]

            if not model_results:
                continue

            success_rate = (
                sum(r.succeeded for r in model_results)
                / len(model_results)
            ) * 100

            avg_tps = mean(
                r.metrics.tokens_per_second
                for r in model_results
            )

            avg_ttft = mean(
                r.metrics.time_to_first_token_ms
                for r in model_results
            )

            avg_latency = mean(
                r.metrics.total_latency_ms
                for r in model_results
            )

            summary[model] = {
                "prompt_count": len(model_results),
                "success_rate_percent": round(
                    success_rate,
                    2,
                ),
                "avg_tokens_per_second": round(
                    avg_tps,
                    2,
                ),
                "avg_ttft_ms": round(
                    avg_ttft,
                    2,
                ),
                "avg_latency_ms": round(
                    avg_latency,
                    2,
                ),
                "memory_info": self._get_memory_usage(
                    model
                ),
            }

        return {
            "model_summary": summary,
            "raw_results": [
                r.model_dump()
                for r in results
            ],
        }

    def _get_memory_usage(
        self,
        model_name: str,
    ) -> str:

        """
        Attempts to parse:
        ollama ps

        Example output:

        NAME            ID      SIZE    PROCESSOR
        llama3.2:latest     ...     2.0 GB  100% GPU
        """

        try:

            output = subprocess.check_output(
                ["ollama", "ps"],
                text=True,
            )

            lines = output.splitlines()

            for line in lines:

                if model_name in line:
                    return line.strip()

            return "Not Loaded"

        except Exception as e:
            return f"Unavailable ({e})"

    def save_results(
        self,
        results: dict,
        output_file: str,
    ) -> None:

        path = Path(output_file)

        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with open(
            path,
            "w",
            encoding="utf-8",
        ) as f:

            json.dump(
                results,
                f,
                indent=2,
                ensure_ascii=False,
            )