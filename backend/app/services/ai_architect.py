from google import genai
from google.genai import types

from app.core.config import settings
from app.schemas.schema_ir import SchemaIR

SYSTEM_PROMPT = """You are an expert database architect.
Given a user request (and optionally an existing database schema), output a clean, normalized, production-ready database schema in the exact JSON structure requested.
Rules:
- Use snake_case for all table and column names.
- Every table should have an `id` primary key column (usually `uuid`).
- Use `references` on foreign key columns to link related tables.
- Only use the allowed canonical data types.
- If an existing schema is provided, preserve existing tables/columns unless the user asks to change or remove them."""


def _strip_defaults(schema: object) -> object:
    """Gemini API rejects 'default' keys in response_schema JSON, and needs 'columns' required."""
    if isinstance(schema, dict):
        cleaned = {
            k: _strip_defaults(v)
            for k, v in schema.items()
            if k != "default"
        }
        if "properties" in cleaned and "columns" in cleaned["properties"]:
            req = list(cleaned.get("required", []))
            if "columns" not in req:
                req.append("columns")
            cleaned["required"] = req
        return cleaned
    if isinstance(schema, list):
        return [_strip_defaults(item) for item in schema]
    return schema


def generate_schema_with_ai(
    prompt: str,
    current_schema: SchemaIR | None = None,
) -> SchemaIR:
    if not settings.gemini_api_key:
        raise ValueError("GEMINI_API_KEY is not configured in backend/.env")

    client = genai.Client(api_key=settings.gemini_api_key)

    user_content = f"User request: {prompt}"
    if current_schema is not None:
        user_content += f"\n\nExisting schema JSON:\n{current_schema.model_dump_json(indent=2)}"

    response = client.models.generate_content(
        model="models/gemini-3.8-flash",
        contents=user_content,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            response_mime_type="application/json",
            response_schema=_strip_defaults(SchemaIR.model_json_schema()),
            temperature=0.2,
        ),
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response")

    return SchemaIR.model_validate_json(response.text)
