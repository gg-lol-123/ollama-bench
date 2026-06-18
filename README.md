# Local LLM Assistant & Benchmark Framework

A local AI assistant and LLM benchmarking framework built with FastAPI, Ollama, and Pydantic for evaluating inference performance, structured output reliability, and model quality.

---

## Overview

This project provides both an offline local AI assistant and a benchmarking framework for evaluating Small Language Models (SLMs) running through Ollama on consumer hardware.

The framework evaluates:

* Tokens per second (TPS)
* Time to First Token (TTFT)
* Total response latency
* Structured JSON output compliance
* Retry-based reliability improvements
* Temperature sensitivity
* Cross-model comparison

The system enforces deterministic structured outputs using Pydantic schemas and automatically retries invalid generations before failing gracefully.

---

## Features

### Structured Generation

* JSON Schema enforcement
* Pydantic validation
* Automatic retry mechanism
* Graceful failure handling

### Performance Benchmarking

* Tokens per second (TPS)
* Time to First Token (TTFT)
* Total latency
* Success rate tracking

### Model Comparison

Benchmarked models:

* llama3.2:latest
* phi3:latest
* qwen2.5:3b

### Temperature Experiments

Evaluates model behavior at:

* 0.0
* 0.3
* 0.7
* 1.0

---

## Architecture

```text
User Request
      │
      ▼
 FastAPI API Layer
      │
      ▼
 Ollama Inference Client
      │
      ▼
 Local Ollama Model
      │
      ▼
 JSON Parsing
      │
      ▼
 Pydantic Validation
      │
      ├── Success
      │       ▼
      │  Return Result
      │
      └── Failure
              ▼
         Retry Once
              │
              ├── Success
              │      ▼
              │ Return Result
              │
              └── Failure
                     ▼
                Log Failure
```

---

## Project Structure

```text
ollama-bench/
│
├── app/
│   ├── main.py
│   ├── config.py
│   ├── inference.py
│   ├── benchmarker.py
│   ├── comparator.py
│   └── schemas.py
│
├── docs/
│   ├── methodology.md
│   └── architecture.md
│
├── prompts/
│   └── benchmark_suite.json
│
├── scripts/
│   ├── temperature_experiment.py
│   └── generate_report.py
│
├── reports/
│   ├── comparison_results.json
│   └── benchmark_report.md
│
├── logs/
├── tests/
│
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Installation

Clone the repository:

```bash
git clone https://github.com/<your-username>/ollama-bench.git
cd ollama-bench
```

Install dependencies:

```bash
pip install -r requirements.txt
```

or

```bash
uv pip install -r requirements.txt
```

Install Ollama and pull models:

```bash
ollama pull llama3.2:latest
ollama pull phi3:latest
ollama pull qwen2.5:3b
```

---

## Running the API

Start FastAPI:

```bash
uv run uvicorn app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/docs
```

---

## Local AI Assistant

In addition to benchmarking, the framework can be used as an offline local AI assistant powered by Ollama models.

### Chat Endpoint

Send a request to:

```text
POST /chat
```

Example request:

```json
{
  "message": "What is machine learning?",
  "model": "llama3.2:latest",
  "temperature": 0.3
}
```

Example response:

```json
{
  "response": "Machine learning is a subset of artificial intelligence...",
  "model": "llama3.2:latest",
  "tokens_generated": 525,
  "latency_ms": 36229.8
}
```

### Supported Models

* llama3.2:latest
* phi3:latest
* qwen2.5:3b

### Assistant Capabilities

* Offline local inference
* General question answering
* Reasoning tasks
* Summarization
* Code review assistance
* Structured JSON generation
* Temperature-controlled responses

All assistant interactions run entirely on local Ollama models without requiring external API calls.


---

## Benchmark Suite

The benchmark suite contains 42 standardized prompts covering:

* Reasoning
* Factual Question Answering
* Summarization
* Code Review
* Creative Generation
* Structured JSON Generation

---

## Benchmark Results

### Hardware

* GPU: NVIDIA GTX 1650 (4GB VRAM)
* Inference Runtime: Ollama

### Model Comparison

| Model           | Success Rate (%) | TPS   | TTFT (ms) | Latency (ms) |
| --------------- | ---------------- | ----- | --------- | ------------ |
| phi3:latest     | 88.10            | 12.64 | 1866.13   | 8705.94      |
| llama3.2:latest | 76.19            | 19.26 | 1508.81   | 4889.02      |
| qwen2.5:3b      | 100.00           | 22.99 | 900.33    | 4509.53      |

---

## Key Findings

1. qwen2.5:3b achieved the highest schema compliance rate (100%).
2. qwen2.5:3b produced the highest throughput.
3. qwen2.5:3b achieved the lowest latency.
4. Structured validation significantly improved output reliability.
5. Retry-based correction recovered invalid generations automatically.

---

## Temperature Study

| Temperature | Avg TPS | Avg Latency (ms) |
| ----------- | ------- | ---------------- |
| 0.0         | 23.11   | 8263.00          |
| 0.3         | 23.51   | 6981.01          |
| 0.7         | 23.27   | 7234.14          |
| 1.0         | 22.61   | 8207.85          |

---

## Documentation

Additional project documentation:

* `docs/methodology.md`
* `docs/architecture.md`
* `reports/benchmark_report.md`

---

## Future Improvements

* Automated quality scoring
* Memory consumption tracking
* Larger benchmark datasets
* Docker deployment
* Dashboard visualization
* Additional model families

---

## Technologies Used

* Python
* FastAPI
* Ollama
* Pydantic
* HTTPX
* Uvicorn
* UV

---

## License

This project is intended for educational, benchmarking, and portfolio purposes.
