"""AI 服务：Ollama 优先 + DeepSeek API 兜底"""

import json
import os
import sys
import asyncio
from typing import AsyncGenerator

import httpx

# 优先用 Ollama，不可用时降级 DeepSeek API
OLLAMA_HOST = "http://127.0.0.1:11434"
OLLAMA_MODEL = "deepseek-r1:7b"

def _load_api_key() -> str:
    paths = []
    if getattr(sys, 'frozen', False):
        paths.append(os.path.join(os.path.dirname(sys.executable), "api_key.txt"))
    paths.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "api_key.txt"))
    for p in paths:
        try:
            with open(p, "r") as f:
                return f.read().strip()
        except Exception:
            continue
    return ""

DEEPSEEK_API_KEY = _load_api_key()

RISK_PROMPT_TEMPLATE = """你是一个专业的金融风控顾问，请根据以下用户风险评估数据生成一份结构化报告。

用户基础信息：
- 年龄区间：{age_range}
- 月收入：{monthly_income}元
- 月负债：{monthly_debt}元
- 风险偏好：{risk_preference}
- 投资经验：{investment_experience}
- 理财目标：{financial_goal}

风险评估结果：
- 综合评分：{total_score}/100分
- 风险等级：{risk_level}

请生成包含以下4个部分的结构化报告，每部分不超过120字：
【基础信息分析】【风险量化评估】【主要风险点】【理财建议】"""

CHAT_SYSTEM_PROMPT = "你是财智风控系统的AI助手，专门回答金融风控和理财规划相关问题。回答专业简洁，适合新手理解。涉及具体投资建议时注明仅供参考。"


class AIService:

    @staticmethod
    async def generate_report(context: dict) -> str:
        prompt = RISK_PROMPT_TEMPLATE.format(
            age_range=context.get("age_range", "未知"),
            monthly_income=context.get("monthly_income", "未知"),
            monthly_debt=context.get("monthly_debt", "未知"),
            risk_preference=context.get("risk_preference", "未知"),
            investment_experience=context.get("investment_experience", "未知"),
            financial_goal=context.get("financial_goal", "未知"),
            total_score=context.get("total_score", 0),
            risk_level=context.get("risk_level", "未知"),
        )
        return await _call_ai(prompt, system="你是一个专业的金融风控顾问。")

    @staticmethod
    async def chat(message: str) -> str:
        return await _call_ai(message, system=CHAT_SYSTEM_PROMPT)

    @staticmethod
    async def chat_stream(message: str) -> AsyncGenerator[str, None]:
        # 优先 Ollama 流式
        try:
            async for token in _stream_ollama(message):
                yield token
            return
        except Exception:
            pass
        # 降级 DeepSeek API 流式
        try:
            async for token in _stream_deepseek(message):
                yield token
            return
        except Exception:
            pass
        # 纯离线兜底
        for char in "抱歉，AI 服务暂时不可用，请检查 Ollama 是否启动或 api_key.txt 是否有效。":
            yield char
            await asyncio.sleep(0.03)


async def _call_ai(prompt: str, system: str = "") -> str:
    # 1. 尝试 Ollama
    try:
        return await _call_ollama(prompt, system)
    except Exception:
        pass
    # 2. 降级 DeepSeek API
    try:
        return await _call_deepseek(prompt, system)
    except Exception:
        pass
    return "错误：Ollama 未启动且 DeepSeek API 不可用，请检查配置。"


async def _call_ollama(prompt: str, system: str = "") -> str:
    full_prompt = f"{system}\n\n用户：{prompt}\n助手：" if system else prompt
    timeout = httpx.Timeout(connect=5.0, read=60.0, write=5.0, pool=5.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        resp = await client.post(
            f"{OLLAMA_HOST}/api/generate",
            json={
                "model": OLLAMA_MODEL,
                "prompt": full_prompt,
                "stream": False,
                "options": {"temperature": 0.7, "top_p": 0.9},
            },
        )
        resp.raise_for_status()
        return resp.json().get("response", "")


async def _call_deepseek(prompt: str, system: str = "") -> str:
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    timeout = httpx.Timeout(connect=5.0, read=60.0, write=5.0, pool=5.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        resp = await client.post(
            "https://api.deepseek.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "deepseek-chat",
                "messages": messages,
                "stream": False,
                "temperature": 0.7,
            },
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]


async def _stream_ollama(message: str) -> AsyncGenerator[str, None]:
    timeout = httpx.Timeout(connect=5.0, read=60.0, write=5.0, pool=5.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        async with client.stream(
            "POST",
            f"{OLLAMA_HOST}/api/generate",
            json={
                "model": OLLAMA_MODEL,
                "prompt": f"{CHAT_SYSTEM_PROMPT}\n\n用户：{message}\n助手：",
                "stream": True,
                "options": {"temperature": 0.7, "top_p": 0.9},
            },
        ) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if not line:
                    continue
                try:
                    token = json.loads(line).get("response", "")
                    if token:
                        yield token
                except json.JSONDecodeError:
                    continue


async def _stream_deepseek(message: str) -> AsyncGenerator[str, None]:
    timeout = httpx.Timeout(connect=5.0, read=60.0, write=5.0, pool=5.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        async with client.stream(
            "POST",
            "https://api.deepseek.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "deepseek-chat",
                "messages": [
                    {"role": "system", "content": CHAT_SYSTEM_PROMPT},
                    {"role": "user", "content": message},
                ],
                "stream": True,
                "temperature": 0.7,
            },
        ) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if not line or not line.startswith("data: "):
                    continue
                data = line[6:]
                if data == "[DONE]":
                    break
                try:
                    content = json.loads(data)["choices"][0]["delta"].get("content", "")
                    if content:
                        yield content
                except (json.JSONDecodeError, KeyError, IndexError):
                    continue
