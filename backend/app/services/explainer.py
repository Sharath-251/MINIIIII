import json

from app.services.llm_adapter import get_llm_adapter


def build_grounded_prompt(items: list[dict], language: str = "English") -> str:
    """Build a strict, grounded prompt for plain-language lab explanation."""
    items_json = json.dumps(items, ensure_ascii=False)
    return (
        "You are a warm, supportive medical report explainer.\n"
        f"Respond in {language} using simple, 8th-grade everyday language.\n"
        "RULES:\n"
        "1. Explain ONLY the extracted values provided below. Do NOT invent or guess missing values.\n"
        "2. If a value or unit is unclear, say 'not clearly readable'.\n"
        "3. NEVER diagnose any condition and NEVER give medication or treatment advice.\n"
        "4. Return valid JSON with this exact structure:\n"
        '{"summary": "...", "term_explanations": [{"name": "...", "plain_explanation": "...", "status": "..."}], '
        '"attention_items": ["..."], "doctor_questions": ["..."]}\n\n'
        f"Extracted lab items:\n{items_json}"
    )


async def generate_explanation(items: list[dict], language: str = "English") -> dict:
    """Call the configured LLM adapter and parse the structured explanation."""
    adapter = get_llm_adapter()
    prompt = build_grounded_prompt(items, language=language)
    raw = await adapter.generate_json(prompt)
    return json.loads(raw)
