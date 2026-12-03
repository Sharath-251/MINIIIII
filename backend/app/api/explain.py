from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.explainer import generate_explanation
from app.services.range_checker import evaluate_lab_items

router = APIRouter()


class ExplainItem(BaseModel):
    raw_name: str | None = None
    name: str
    value: float
    unit: str | None = None
    ref_low: float | None = None
    ref_high: float | None = None
    status: str | None = None
    is_critical: bool = False


class ExplainRequest(BaseModel):
    items: list[ExplainItem]
    language: str = "English"


@router.post("/explain")
async def explain_report(req: ExplainRequest):
    if not req.items:
        raise HTTPException(status_code=400, detail="No lab items provided to explain.")
    try:
        evaluated = evaluate_lab_items(
            [
                {
                    "raw_name": item.raw_name or item.name,
                    "value": item.value,
                    "unit": item.unit,
                    "printed_low": item.ref_low,
                    "printed_high": item.ref_high,
                }
                for item in req.items
            ]
        )
        explanation = await generate_explanation(evaluated, language=req.language)
        return {"items": evaluated, "explanation": explanation}
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Explanation service error: {exc}",
        ) from exc
