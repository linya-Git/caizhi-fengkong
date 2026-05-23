"""评估记录 ORM 模型（SQLite）"""

from datetime import datetime

from sqlalchemy import String, Integer, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Assessment(Base):
    __tablename__ = "assessments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )

    age_range: Mapped[str] = mapped_column(String(32))
    monthly_income: Mapped[str] = mapped_column(String(32))
    monthly_debt: Mapped[str] = mapped_column(String(32))
    risk_preference: Mapped[str] = mapped_column(String(32))
    investment_experience: Mapped[str] = mapped_column(String(32))
    financial_goal: Mapped[str] = mapped_column(String(64))

    total_score: Mapped[int] = mapped_column(Integer)
    risk_level: Mapped[str] = mapped_column(String(16))

    ai_report: Mapped[str | None] = mapped_column(String(4000), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    user: Mapped["User"] = relationship("User", back_populates="assessments")
