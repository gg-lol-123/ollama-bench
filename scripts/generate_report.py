import json
from pathlib import Path


def load_json(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


comparison_data = load_json(
    "reports/comparison_results.json"
)

temperature_data = load_json(
    "results/temperature_results.json"
)

Path("reports").mkdir(exist_ok=True)

report_path = Path(
    "reports/benchmark_report.md"
)

with open(
    report_path,
    "w",
    encoding="utf-8",
) as report:

    report.write(
        "# Ollama Model Benchmark Report\n\n"
    )

    report.write(
        "## Project Overview\n\n"
    )

    report.write(
        "This project evaluates local Large Language Models "
        "running through Ollama with structured JSON output "
        "validation using Pydantic. The system measures "
        "inference performance, schema compliance, output "
        "quality, and temperature sensitivity.\n\n"
    )

    report.write(
        "## Hardware\n\n"
    )

    report.write(
        "- GPU: NVIDIA GTX 1650 4GB\n"
    )

    report.write(
        "- Inference Backend: Ollama\n"
    )

    report.write(
        "- API Layer: FastAPI\n"
    )

    report.write(
        "- Validation: Pydantic\n\n"
    )

    report.write(
        "## Model Comparison\n\n"
    )

    report.write(
        "| Model | Success Rate (%) | Tokens/sec | TTFT (ms) | Latency (ms) |\n"
    )

    report.write(
        "|-------|-------|-------|-------|-------|\n"
    )

    model_summary = comparison_data[
        "model_summary"
    ]

    best_tps_model = None
    best_tps = 0

    best_latency_model = None
    best_latency = float("inf")

    for model, stats in model_summary.items():

        report.write(
            f"| {model} | "
            f"{stats['success_rate_percent']:.2f} | "
            f"{stats['avg_tokens_per_second']:.2f} | "
            f"{stats['avg_ttft_ms']:.2f} | "
            f"{stats['avg_latency_ms']:.2f} |\n"
        )

        if (
            stats["avg_tokens_per_second"]
            > best_tps
        ):
            best_tps = (
                stats["avg_tokens_per_second"]
            )
            best_tps_model = model

        if (
            stats["avg_latency_ms"]
            < best_latency
        ):
            best_latency = (
                stats["avg_latency_ms"]
            )
            best_latency_model = model

    report.write("\n")

    report.write(
        "## Temperature Experiment\n\n"
    )

    temperatures = {}

    for result in temperature_data:

        temp = result["temperature"]

        temperatures.setdefault(
            temp,
            {
                "count": 0,
                "tps": 0,
                "latency": 0,
            },
        )

        temperatures[temp]["count"] += 1

        temperatures[temp]["tps"] += (
            result["tokens_per_second"]
        )

        temperatures[temp]["latency"] += (
            result["latency_ms"]
        )

    report.write(
        "| Temperature | Avg TPS | Avg Latency (ms) |\n"
    )

    report.write(
        "|------------|------------|------------|\n"
    )

    for temp, values in temperatures.items():

        avg_tps = (
            values["tps"]
            / values["count"]
        )

        avg_latency = (
            values["latency"]
            / values["count"]
        )

        report.write(
            f"| {temp} | "
            f"{avg_tps:.2f} | "
            f"{avg_latency:.2f} |\n"
        )

    report.write("\n")

    report.write(
        "## Analysis\n\n"
    )

    report.write(
        f"- Fastest model by throughput: "
        f"**{best_tps_model}** "
        f"({best_tps:.2f} TPS)\n"
    )

    report.write(
        f"- Lowest latency model: "
        f"**{best_latency_model}** "
        f"({best_latency:.2f} ms)\n"
    )

    report.write(
        "- Structured output validation "
        "was enforced using Pydantic.\n"
    )

    report.write(
        "- Invalid responses triggered "
        "an automatic retry mechanism.\n"
    )

    report.write(
        "- All benchmarking was performed "
        "on the same hardware for fairness.\n\n"
    )

    report.write(
        "## Conclusion\n\n"
    )

    report.write(
        "The benchmark demonstrates the trade-offs "
        "between response speed, reliability, and "
        "output quality across multiple local models. "
        "Structured generation combined with schema "
        "validation significantly improves reliability "
        "for downstream applications.\n"
    )

print(
    f"Report generated: {report_path}"
)