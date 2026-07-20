"""Shared model generation settings."""

from google.genai import types


DETERMINISTIC_GENERATION_CONFIG = types.GenerateContentConfig(
    temperature=0,
    top_p=1,
)
