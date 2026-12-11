import json
from openai import AsyncOpenAI
from app.core.config import settings
from app.schemas.sermon import GeneratedSermonNotes

SYSTEM_INSTRUCTIONS = """You are a careful sermon documentation assistant. Create faithful, useful notes from the supplied sermon transcript. Never invent statements and attribute them to the preacher. Separate transcript-supported content from AI-added biblical context. Only list a scripture as preached when the transcript supports it. Do not fabricate quotations or Bible references. Mark uncertain references for human review. Preserve the preacher's intended meaning. Return valid JSON matching the requested schema."""

async def generate_notes(transcript: str) -> GeneratedSermonNotes:
    if not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY is not configured")
    client = AsyncOpenAI(api_key=settings.openai_api_key)
    schema = GeneratedSermonNotes.model_json_schema()
    response = await client.chat.completions.create(
        model=settings.openai_model,
        temperature=0.2,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_INSTRUCTIONS},
            {"role": "user", "content": "Create structured sermon notes from this transcript.\n\nTRANSCRIPT:\n" + transcript},
        ],
    )
    content = response.choices[0].message.content
    if not content: raise RuntimeError("AI returned an empty response")
    return GeneratedSermonNotes.model_validate(json.loads(content))
