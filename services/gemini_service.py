"""Gemini Vision integration and local schema validation."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image, UnidentifiedImageError

load_dotenv()

CLOTHING_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "item_type": {"type": "string"},
        "primary_color": {"type": "string"},
        "style": {"type": "string"},
        "occasion": {"type": "string"},
        "season": {"type": "string"},
    },
    "required": ["item_type", "primary_color", "style", "occasion", "season"],
    "additionalProperties": False,
}

REQUIRED_FIELDS = tuple(CLOTHING_SCHEMA["required"])


class GeminiServiceError(RuntimeError):
    """Raised when Gemini analysis or validation fails."""


class GeminiClothingService:
    """Service wrapper around Gemini Vision.

    The rest of the app calls this class rather than the SDK directly. That
    gives the project one place to manage prompts, response schema settings,
    image validation, and model/provider exceptions.
    """

    def __init__(self, prompt_path: str = "prompts/clothing_prompt.txt") -> None:
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise GeminiServiceError(
                "Gemini API key is missing. Add GEMINI_API_KEY or GOOGLE_API_KEY to your .env file."
            )

        self.model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        self.client = genai.Client(api_key=api_key)
        self.prompt = self._load_prompt(prompt_path)

    def analyze_clothing_image(self, image_path: str | Path) -> dict[str, str]:
        """Analyze a local image and return validated clothing metadata."""
        path = Path(image_path).expanduser().resolve()
        self._validate_image_path(path)

        try:
            image = Image.open(path)
            response = self.client.models.generate_content(
                model=self.model,
                contents=[self.prompt, image],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_json_schema=CLOTHING_SCHEMA,
                    temperature=0.1,
                ),
            )
        except GeminiServiceError:
            raise
        except Exception as exc:
            raise GeminiServiceError(f"Gemini image analysis failed: {exc}") from exc
        finally:
            try:
                image.close()
            except UnboundLocalError:
                pass

        return self._parse_and_validate_response(response.text)

    @staticmethod
    def _load_prompt(prompt_path: str) -> str:
        path = Path(prompt_path)
        if not path.exists():
            raise GeminiServiceError(f"Prompt file not found: {path}")
        return path.read_text(encoding="utf-8").strip()

    @staticmethod
    def _validate_image_path(path: Path) -> None:
        if not path.exists():
            raise GeminiServiceError(f"Image file not found: {path}")
        if not path.is_file():
            raise GeminiServiceError(f"Image path is not a file: {path}")

        try:
            with Image.open(path) as image:
                image.verify()
        except UnidentifiedImageError as exc:
            raise GeminiServiceError(f"Unsupported or invalid image file: {path}") from exc
        except OSError as exc:
            raise GeminiServiceError(f"Could not read image file: {path}") from exc

    @staticmethod
    def _parse_and_validate_response(raw_text: str | None) -> dict[str, str]:
        if not raw_text:
            raise GeminiServiceError("Gemini returned an empty response.")

        try:
            parsed = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            raise GeminiServiceError(f"Gemini returned invalid JSON: {raw_text}") from exc

        if not isinstance(parsed, dict):
            raise GeminiServiceError("Gemini response must be a JSON object.")

        unexpected = set(parsed) - set(REQUIRED_FIELDS)
        missing = [field for field in REQUIRED_FIELDS if field not in parsed]
        if missing or unexpected:
            raise GeminiServiceError(
                f"Gemini response schema mismatch. Missing={missing}, unexpected={sorted(unexpected)}"
            )

        normalized: dict[str, str] = {}
        for field in REQUIRED_FIELDS:
            value = parsed[field]
            if not isinstance(value, str):
                raise GeminiServiceError(f"Field '{field}' must be a string.")
            normalized[field] = value.strip()

        return normalized
