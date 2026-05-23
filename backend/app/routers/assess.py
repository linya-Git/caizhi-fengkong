"""风险评估路由：提交评估、实时预览、历史记录"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.assessment import (
    AssessSubmitRequest,
    AssessPreviewRequest,
    AssessResponse,
)
from app.repositories.assessment_repo import AssessmentRepository
from app.services.risk_service import RiskService
from app.services.ai_service import AIService
from app.dependencies import get_current_user_id

router = APIRouter(prefix="/api/assess", tags=["风险评估"])


@router.post("/preview")
async def preview(body: AssessPreviewRequest):
    total, level = RiskService.calculate(body.model_dump())
    return {"total_score": total, "risk_level": level}


@router.post("/submit", response_model=AssessResponse)
async def submit(
    body: AssessSubmitRequest,
    db: AsyncSession = Depends(get_db),
    user_id: int | None = Depends(get_current_user_id),
):
    data = body.model_dump()
    total, level = RiskService.calculate(data)
    assessment_id = None

    if user_id:
        repo = AssessmentRepository(db)
        record = await repo.create({
            "user_id": user_id,
            "age_range": data["age_range"],
            "monthly_income": data["monthly_income"],
            "monthly_debt": data["monthly_debt"],
            "risk_preference": data["risk_preference"],
            "investment_experience": data["investment_experience"],
            "financial_goal": data["financial_goal"],
            "total_score": total,
            "risk_level": level,
        })
        assessment_id = record.id
        try:
            report_text = await AIService.generate_report({**data, "total_score": total, "risk_level": level})
            await repo.update_report(record.id, report_text)
        except Exception:
            pass

    return {
        "total_score": total,
        "risk_level": level,
        "assessment_id": str(assessment_id) if assessment_id else None,
    }


@router.get("/history")
async def history(
    db: AsyncSession = Depends(get_db),
    user_id: int | None = Depends(get_current_user_id),
):
    if not user_id:
        return {"assessments": []}

    records = await AssessmentRepository(db).get_by_user_id(user_id, limit=20)
    return {
        "assessments": [
            {
                "id": r.id,
                "total_score": r.total_score,
                "risk_level": r.risk_level,
                "age_range": r.age_range,
                "monthly_income": r.monthly_income,
                "risk_preference": r.risk_preference,
                "investment_experience": r.investment_experience,
                "financial_goal": r.financial_goal,
                "created_at": r.created_at.isoformat() if r.created_at else "",
            }
            for r in records
        ]
    }


@router.get("/detail/{assessment_id}")
async def detail(
    assessment_id: int,
    db: AsyncSession = Depends(get_db),
):
    record = await AssessmentRepository(db).get_by_id(assessment_id)
    if not record:
        return {"detail": "记录不存在"}

    data = {
        "age_range": record.age_range,
        "monthly_income": record.monthly_income,
        "monthly_debt": record.monthly_debt,
        "risk_preference": record.risk_preference,
        "investment_experience": record.investment_experience,
        "financial_goal": record.financial_goal,
    }
    radar = RiskService.get_dimension_scores(data)
    portfolio = RiskService.get_portfolio(record.total_score)

    return {
        "id": record.id,
        "total_score": record.total_score,
        "risk_level": record.risk_level,
        "ai_report": record.ai_report,
        "radar": radar,
        "portfolio": portfolio,
        "created_at": record.created_at.isoformat() if record.created_at else "",
    }
