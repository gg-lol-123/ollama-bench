# System Architecture

## Overview

The system is designed to benchmark local language models while enforcing structured and deterministic outputs.

---

## High-Level Flow

```text
User Request
      │
      ▼
 FastAPI Endpoint
      │
      ▼
 Ollama Inference Client
      │
      ▼
 Local Ollama Model
      │
      ▼
 JSON Response
      │
      ▼
 Pydantic Validation
      │
      ├── Success
      │        ▼
      │   Return Result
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

## Components

### FastAPI Layer

Responsibilities:

* API exposure
* Request handling
* Response serialization

Endpoints:

* /generate
* /benchmark
* /compare
* /health

---

### Ollama Inference Client

Responsibilities:

* Model communication
* Streaming token collection
* Metric calculation

Collected metrics:

* Tokens per second
* Time to first token
* Total latency

---

### Validation Layer

Implemented using Pydantic.

Responsibilities:

* JSON parsing
* Schema enforcement
* Type validation

---

### Retry Layer

If validation fails:

1. Validation error is captured
2. Model is re-prompted
3. Response is validated again

This improves reliability while preserving automation.

---

### Failure Logging

Persistent logs contain:

* Raw model output
* Validation error
* Prompt
* Model name

These logs help diagnose structured generation failures.

---

## Design Goals

The architecture was designed around:

* Determinism
* Reliability
* Reproducibility
* Extensibility

The framework can be extended to benchmark additional models and schemas with minimal code changes.
