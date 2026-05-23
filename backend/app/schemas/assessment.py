"""风险评估相关 schemas"""

from pydantic import BaseModel, Field


class AssessSubmitRequest(BaseModel):
    age_range: str = Field(..., alias="ageRange")
    monthly_income: str = Field(..., alias="monthlyIncome")
    monthly_debt: str = Field(..., alias="monthlyDebt")
    risk_preference: str = Field(..., alias="riskPreference")
    investment_experience: str = Field(..., alias="investmentExperience")
    financial_goal: str = Field(..., alias="financialGoal")


class AssessPreviewRequest(BaseModel):
    monthly_income: str = Field(..., alias="monthlyIncome")
    monthly_debt: str = Field(..., alias="monthlyDebt")
    risk_preference: str = Field(..., alias="riskPreference")
    investment_experience: str = Field(..., alias="investmentExperience")


class AssessResponse(BaseModel):
    total_score: int
    risk_level: str
    assessment_id: str | None = None


class ChartData(BaseModel):
    radar: list[dict]
    portfolio: list[dict]
    total_score: int


class ReportResponse(BaseModel):
    total_score: int
    risk_level: str
    ai_report: str
    chart_data: ChartData
