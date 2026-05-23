"""评估记录数据访问层（SQLite）"""

from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.assessment import Assessment


class AssessmentRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, data: dict) -> Assessment:
        assessment = Assessment(**data)
        self.db.add(assessment)
        await self.db.commit()
        await self.db.refresh(assessment)
        return assessment

    async def get_by_user_id(self, user_id: int, limit: int = 10) -> list[Assessment]:
        result = await self.db.execute(
            select(Assessment)
            .where(Assessment.user_id == user_id)
            .order_by(desc(Assessment.created_at))
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_by_id(self, assessment_id: int) -> Assessment | None:
        result = await self.db.execute(
            select(Assessment).where(Assessment.id == assessment_id)
        )
        return result.scalar_one_or_none()

    async def update_report(self, assessment_id: int, report: str) -> None:
        assessment = await self.get_by_id(assessment_id)
        if assessment:
            assessment.ai_report = report
            await self.db.commit()
