"""风险评估服务：评分计算与逻辑"""


class RiskService:
    # 月收入 → 0-10 分
    INCOME_SCORE = {
        "3000": 2, "6000": 4, "10000": 6, "15000": 8, "20000": 10,
    }
    # 月负债 → 0-10 分（负债越低分越高）
    DEBT_SCORE = {
        "1000": 10, "3000": 8, "5000": 6, "8000": 4, "12000": 2,
    }
    # 风险偏好 → 0-10 分（保守高分）
    RISK_SCORE = {
        "保守型": 8, "稳健型": 6, "平衡型": 5, "成长型": 3, "激进型": 1,
    }
    # 投资经验 → 0-10 分
    EXP_SCORE = {
        "无经验": 1, "少量经验": 3, "一般经验": 5, "较丰富": 7, "非常丰富": 10,
    }

    @classmethod
    def calculate(cls, data: dict) -> tuple[int, str]:
        """返回 (总分, 风险等级)"""
        income = cls.INCOME_SCORE.get(data.get("monthly_income", ""), 0)
        debt = cls.DEBT_SCORE.get(data.get("monthly_debt", ""), 0)
        risk = cls.RISK_SCORE.get(data.get("risk_preference", ""), 0)
        exp = cls.EXP_SCORE.get(data.get("investment_experience", ""), 0)

        # 月收入 20%、月负债 30%、风险偏好 20%、投资经验 30%
        total = round((income * 0.2 + debt * 0.3 + risk * 0.2 + exp * 0.3) * 10)

        if total >= 80:
            level = "低风险"
        elif total >= 60:
            level = "中风险"
        else:
            level = "高风险"

        return total, level

    @classmethod
    def get_dimension_scores(cls, data: dict) -> list[dict]:
        """返回各维度得分，用于前端雷达图"""
        return [
            {"name": "月收入", "value": cls.INCOME_SCORE.get(data.get("monthly_income", ""), 0)},
            {"name": "月负债", "value": cls.DEBT_SCORE.get(data.get("monthly_debt", ""), 0)},
            {"name": "风险偏好", "value": cls.RISK_SCORE.get(data.get("risk_preference", ""), 0)},
            {"name": "投资经验", "value": cls.EXP_SCORE.get(data.get("investment_experience", ""), 0)},
        ]

    @classmethod
    def get_portfolio(cls, total_score: int) -> list[dict]:
        """根据风险评估结果推荐资产配置"""
        if total_score >= 80:
            return [
                {"name": "货币基金", "value": 30},
                {"name": "债券", "value": 40},
                {"name": "指数基金", "value": 20},
                {"name": "股票", "value": 10},
            ]
        elif total_score >= 60:
            return [
                {"name": "货币基金", "value": 20},
                {"name": "债券", "value": 30},
                {"name": "指数基金", "value": 30},
                {"name": "股票", "value": 20},
            ]
        else:
            return [
                {"name": "货币基金", "value": 10},
                {"name": "债券", "value": 20},
                {"name": "指数基金", "value": 40},
                {"name": "股票", "value": 30},
            ]
