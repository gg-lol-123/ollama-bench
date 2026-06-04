# Benchmarking Methodology

## Objective

The goal of this project is to evaluate local Large Language Models running through Ollama under structured generation constraints.

The benchmark focuses on:

* Inference performance
* Schema compliance
* Reliability
* Temperature sensitivity
* Cross-model comparison

---

## Hardware Configuration

All experiments were conducted on the same machine to ensure fair comparison.

### System

* GPU: NVIDIA GTX 1650 (4GB VRAM)
* Operating System: Windows
* Inference Runtime: Ollama

---

## Models Evaluated

The following models were selected due to their ability to run efficiently on consumer hardware:

1. llama3.2:latest
2. phi3:latest
3. qwen2.5:3b

---

## Prompt Suite

A benchmark suite containing 42 prompts was created.

The prompts cover:

* Logical reasoning
* Factual question answering
* Summarization
* Code review
* Structured JSON generation

Each model receives identical prompts.

---

## Structured Output Validation

Each response is required to conform to a predefined Pydantic schema.

Workflow:

1. Generate response
2. Parse JSON
3. Validate using Pydantic
4. Retry once on failure
5. Log failures if validation still fails

This process ensures deterministic machine-readable outputs.

---

## Metrics Collected

### Tokens Per Second (TPS)

Measures generation throughput.

Formula:

TPS = Generated Tokens / Generation Time

---

### Time To First Token (TTFT)

Measures responsiveness.

Definition:

Time elapsed between request submission and receipt of the first generated token.

---

### Total Latency

Measures end-to-end completion time.

Definition:

Time elapsed between request submission and complete response generation.

---

## Temperature Experiment

The following temperatures were evaluated:

* 0.0
* 0.3
* 0.7
* 1.0

The objective was to observe the impact of randomness on:

* Latency
* Throughput
* Structured output reliability

---

## Fairness Considerations

To ensure fair comparison:

* Same hardware
* Same prompt suite
* Same validation rules
* Same inference framework
* Same benchmarking procedure

were used for every model.

---

## Limitations

* Single hardware platform
* Limited model size range
* No human evaluation scoring
* No memory profiling

These limitations provide opportunities for future work.
