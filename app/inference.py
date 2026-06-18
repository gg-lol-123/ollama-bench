import json
import time
from pathlib import Path
from typing import Type

import httpx
from pydantic import BaseModel, ValidationError

from app.config import settings
from app.schemas import (
    GracefulFailure,
    InferenceMetrics,
    InferenceResult,
)


class OllamaInferenceClient:
    def __init__(self) -> None:
        self.base_url = settings.ollama_base_url

    def _clean_json_output(self, text: str) -> str:
        """
        Remove markdown code fences that some models
        wrap around JSON responses.
        """

        text = text.strip()

        if text.startswith("```json"):
            text = text[len("```json"):]

        if text.startswith("```JSON"):
            text = text[len("```JSON"):]

        if text.startswith("```Json"):
            text = text[len("```Json"):]

        if text.startswith("```"):
            text = text[len("```"):]

        if text.endswith("```"):
            text = text[:-3]

        return text.strip()

    async def generate(
        self,
        prompt: str,
        model: str,
        schema: Type[BaseModel],
        temperature: float | None = None,
    ) -> InferenceResult:
        """
        Attempt 1:
            Prompt → JSON parse → Pydantic validate

        Attempt 2:
            Re-prompt with validation error

        Fail:
            Return GracefulFailure
        """

        if temperature is None:
            temperature = settings.default_temperature

        attempt_1 = await self._single_attempt(
            prompt=prompt,
            model=model,
            schema=schema,
            temperature=temperature,
        )

        if attempt_1["success"]:
            return attempt_1["result"]

        retry_prompt = f"""
Your previous response failed validation.

Validation error:
{attempt_1["error"]}

Return ONLY valid JSON matching the schema.

Original task:
{prompt}
"""

        attempt_2 = await self._single_attempt(
            prompt=retry_prompt,
            model=model,
            schema=schema,
            temperature=temperature,
        )

        if attempt_2["success"]:
            return attempt_2["result"]

        failure = GracefulFailure(
            raw_output=attempt_2["raw_output"],
            error_message=str(attempt_2["error"]),
            attempt_count=2,
            model=model,
            prompt=prompt,
        )

        self._log_failure(failure)

        return InferenceResult(
            data=None,
            failure=failure,
            metrics=attempt_2["metrics"],
            raw_output=attempt_2["raw_output"],
            succeeded=False,
        )
    async def chat(
        self,
        message: str,
        model: str,
        temperature: float | None = None,
    ):
        if temperature is None:
            temperature = settings.default_temperature

        start_time = time.perf_counter()

        first_token_time = None
        final_chunk = None

        collected_text = []

        async with httpx.AsyncClient(
            timeout=settings.request_timeout_seconds
        ) as client:

            async with client.stream(
                "POST",
                f"{self.base_url}/api/generate",
                json={
                    "model": model,
                    "prompt": message,
                    "stream": True,
                    "options": {
                        "temperature": temperature
                    },
                },
            ) as response:
                async for line in response.aiter_lines():
                    if not line:
                        continue
                    chunk = json.loads(line)
                    if first_token_time is None:
                        first_token_time = time.perf_counter()
                    if "response" in chunk:
                        collected_text.append(chunk["response"])
                    if chunk.get("done", False):
                        final_chunk = chunk

        end_time = time.perf_counter()

        response_text = "".join(collected_text).strip()

        total_latency_ms = (end_time - start_time) * 1000

        tokens_generated = 0

        if final_chunk:
            tokens_generated = final_chunk.get(
                "eval_count",
                0,
            )

        return {
            "response": response_text,
            "model": model,
            "tokens_generated": tokens_generated,
            "latency_ms": round(
                total_latency_ms,
                2,
            ),
        }

    async def _single_attempt(
        self,
        prompt: str,
        model: str,
        schema: Type[BaseModel],
        temperature: float,
    ) -> dict:

        schema_json = json.dumps(
            schema.model_json_schema(),
            indent=2,
        )

        system_prompt = f"""
You are a JSON generation engine.

Return ONLY valid JSON.

Do not use markdown.
Do not use code fences.
Do not explain anything.

JSON Schema:
{schema_json}
"""

        start_time = time.perf_counter()

        first_token_time = None
        final_chunk = None

        collected_text = []

        async with httpx.AsyncClient(
            timeout=settings.request_timeout_seconds
        ) as client:

            async with client.stream(
                "POST",
                f"{self.base_url}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "system": system_prompt,
                    "stream": True,
                    "options": {
                        "temperature": temperature,
                    },
                },
            ) as response:

                async for line in response.aiter_lines():

                    if not line:
                        continue

                    chunk = json.loads(line)

                    if first_token_time is None:
                        first_token_time = time.perf_counter()

                    if "response" in chunk:
                        collected_text.append(
                            chunk["response"]
                        )

                    if chunk.get("done", False):
                        final_chunk = chunk

        end_time = time.perf_counter()

        raw_output = "".join(
            collected_text
        ).strip()

        ttft_ms = (
            (first_token_time - start_time) * 1000
            if first_token_time
            else 0
        )

        total_latency_ms = (
            end_time - start_time
        ) * 1000

        eval_count = (
            final_chunk.get("eval_count", 0)
            if final_chunk
            else 0
        )

        eval_duration = (
            final_chunk.get("eval_duration", 0)
            if final_chunk
            else 0
        )

        tokens_per_second = 0.0

        if eval_duration > 0:
            tokens_per_second = (
                eval_count
                / (eval_duration / 1e9)
            )

        metrics = InferenceMetrics(
            tokens_per_second=round(
                tokens_per_second,
                2,
            ),
            time_to_first_token_ms=round(
                ttft_ms,
                2,
            ),
            total_latency_ms=round(
                total_latency_ms,
                2,
            ),
            tokens_generated=eval_count,
            model=model,
        )

        try:
            cleaned_output = self._clean_json_output(
                raw_output
            )

            parsed = json.loads(
                cleaned_output
            )

            validated = schema.model_validate(
                parsed
            )

            result = InferenceResult(
                data=validated.model_dump(),
                failure=None,
                metrics=metrics,
                raw_output=raw_output,
                succeeded=True,
            )

            return {
                "success": True,
                "result": result,
            }

        except (
            json.JSONDecodeError,
            ValidationError,
        ) as e:

            return {
                "success": False,
                "error": str(e),
                "raw_output": raw_output,
                "metrics": metrics,
            }

    def _log_failure(
        self,
        failure: GracefulFailure,
    ) -> None:

        if not settings.log_failures:
            return

        path = Path(
            settings.failure_log_path
        )

        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with open(
            path,
            "a",
            encoding="utf-8",
        ) as f:

            f.write(
                json.dumps(
                    failure.model_dump(),
                    ensure_ascii=False,
                )
                + "\n"
            )