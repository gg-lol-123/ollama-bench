import json
import asyncio
from pathlib import Path

from app.config import settings
from app.inference import OllamaInferenceClient
from app.schemas import (
    BenchmarkPrompt,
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


async def main():
    print("Loading benchmark suite...")

    benchmark_path = Path("prompts/benchmark_suite.json")

    with open(benchmark_path, "r", encoding="utf-8") as f:
        raw_prompts = json.load(f)

    prompts = [
        BenchmarkPrompt.model_validate(p)
        for p in raw_prompts
    ]

    # Select first 5 prompts
    selected_prompts = prompts[:5]

    temperatures = settings.temperature_presets

    client = OllamaInferenceClient()

    results = []

    print(
        f"Running {len(selected_prompts)} prompts "
        f"across {len(temperatures)} temperatures..."
    )

    for prompt in selected_prompts:

        schema = SCHEMA_MAP[prompt.output_schema]

        for temperature in temperatures:

            print(
                f"[{temperature}] "
                f"{prompt.id}"
            )

            result = await client.generate(
                prompt=prompt.prompt,
                model="qwen2.5:3b",
                schema=schema,
                temperature=temperature,
            )

            results.append(
                {
                    "prompt_id": prompt.id,
                    "temperature": temperature,
                    "succeeded": result.succeeded,
                    "tokens_per_second": (
                        result.metrics.tokens_per_second
                    ),
                    "ttft_ms": (
                        result.metrics.time_to_first_token_ms
                    ),
                    "latency_ms": (
                        result.metrics.total_latency_ms
                    ),
                    "output": result.raw_output,
                }
            )

    Path("results").mkdir(
        exist_ok=True
    )

    output_file = (
        Path("results")
        / "temperature_results.json"
    )

    with open(
        output_file,
        "w",
        encoding="utf-8",
    ) as f:

        json.dump(
            results,
            f,
            indent=2,
            ensure_ascii=False,
        )

    print()
    print("=" * 50)
    print("Temperature experiment completed")
    print("=" * 50)
    print(f"Results saved to {output_file}")

    successful = [
        r for r in results
        if r["succeeded"]
    ]

    success_rate = (
        len(successful)
        / len(results)
        * 100
    )

    avg_tps = sum(
        r["tokens_per_second"]
        for r in results
    ) / len(results)

    avg_latency = sum(
        r["latency_ms"]
        for r in results
    ) / len(results)

    print(
        f"Success Rate: "
        f"{success_rate:.2f}%"
    )

    print(
        f"Average TPS: "
        f"{avg_tps:.2f}"
    )

    print(
        f"Average Latency: "
        f"{avg_latency:.2f} ms"
    )


if __name__ == "__main__":
    asyncio.run(main())