# Ollama Model Benchmark Report

## Project Overview

This project evaluates local Large Language Models running through Ollama with structured JSON output validation using Pydantic. The system measures inference performance, schema compliance, output quality, and temperature sensitivity.

## Hardware

- GPU: NVIDIA GTX 1650 4GB
- Inference Backend: Ollama
- API Layer: FastAPI
- Validation: Pydantic

## Model Comparison

| Model | Success Rate (%) | Tokens/sec | TTFT (ms) | Latency (ms) |
|-------|-------|-------|-------|-------|
| phi3:latest | 88.10 | 12.64 | 1866.13 | 8705.94 |
| llama3.2:latest | 76.19 | 19.26 | 1508.81 | 4889.02 |
| qwen2.5:3b | 100.00 | 22.99 | 900.33 | 4509.53 |

## Temperature Experiment

| Temperature | Avg TPS | Avg Latency (ms) |
|------------|------------|------------|
| 0.0 | 23.11 | 8263.00 |
| 0.3 | 23.51 | 6981.01 |
| 0.7 | 23.27 | 7234.14 |
| 1.0 | 22.61 | 8207.85 |

## Analysis

- Fastest model by throughput: **qwen2.5:3b** (22.99 TPS)
- Lowest latency model: **qwen2.5:3b** (4509.53 ms)
- Structured output validation was enforced using Pydantic.
- Invalid responses triggered an automatic retry mechanism.
- All benchmarking was performed on the same hardware for fairness.

## Conclusion

The benchmark demonstrates the trade-offs between response speed, reliability, and output quality across multiple local models. Structured generation combined with schema validation significantly improves reliability for downstream applications.
