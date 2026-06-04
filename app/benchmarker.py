from statistics import mean, stdev
from typing import Type

from pydantic import BaseModel

from app.config import settings
from app.inference import OllamaInferenceClient


class BenchmarkRunner:
    def __init__(self) -> None:
        self.client = OllamaInferenceClient()

    async def benchmark_prompt(
        self,
        prompt: str,
        model: str,
        schema: Type[BaseModel],
        runs: int | None = None,
        temperature: float | None = None,
    ) -> dict:

        runs = runs or settings.benchmark_runs

        results = []

        for _ in range(runs):
            result = await self.client.generate(
                prompt=prompt,
                model=model,
                schema=schema,
                temperature=temperature,
            )

            results.append(result)

        tps_values = [
            r.metrics.tokens_per_second
            for r in results
        ]

        ttft_values = [
            r.metrics.time_to_first_token_ms
            for r in results
        ]

        latency_values = [
            r.metrics.total_latency_ms
            for r in results
        ]

        success_rate = (
            sum(r.succeeded for r in results) / runs
        ) * 100

        return {
            "model": model,
            "runs": runs,
            "success_rate_percent": round(success_rate, 2),

            "tokens_per_second": self._metric_summary(
                tps_values
            ),

            "time_to_first_token_ms": self._metric_summary(
                ttft_values
            ),

            "total_latency_ms": self._metric_summary(
                latency_values
            ),

            "raw_results": results,
        }

    def _metric_summary(self, values: list[float]) -> dict:

        if len(values) == 1:
            return {
                "mean": values[0],
                "std": 0.0,
                "min": values[0],
                "max": values[0],
            }

        return {
            "mean": round(mean(values), 2),
            "std": round(stdev(values), 2),
            "min": round(min(values), 2),
            "max": round(max(values), 2),
        }