"""AI 报告路由"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.assessment import ReportResponse
from app.services.risk_service import RiskService
from app.services.ai_service import AIService
from app.repositories.assessment_repo import AssessmentRepository

router = APIRouter(prefix="/api/report", tags=["AI报告"])


@router.post("/generate", response_model=ReportResponse)
async def generate_report(
    data: dict,
    db: AsyncSession = Depends(get_db),
):
    mapped = {
        "age_range": data.get("ageRange", ""),
        "monthly_income": data.get("monthlyIncome", ""),
        "monthly_debt": data.get("monthlyDebt", ""),
        "risk_preference": data.get("riskPreference", ""),
        "investment_experience": data.get("investmentExperience", ""),
        "financial_goal": data.get("financialGoal", ""),
    }
    total, level = RiskService.calculate(mapped)
    report = await AIService.generate_report({**mapped, "total_score": total, "risk_level": level})
    radar = RiskService.get_dimension_scores(mapped)
    portfolio = RiskService.get_portfolio(total)

    # 如果传入了 assessment_id，保存 AI 报告
    if data.get("assessmentId"):
        try:
            await AssessmentRepository(db).update_report(int(data["assessmentId"]), report)
        except Exception:
            pass

    return {
        "total_score": total,
        "risk_level": level,
        "ai_report": report,
        "chart_data": {
            "radar": radar,
            "portfolio": portfolio,
            "total_score": total,
        },
    }
