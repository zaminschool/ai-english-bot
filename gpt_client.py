import os
import logging
from openai import AsyncOpenAI
from state import (
    SYSTEM_PROMPT, MODE_SYSTEM_PROMPTS,
    MAX_HISTORY, GPT_HISTORY_WINDOW, POINTS_PER_MESSAGE,
)

logger = logging.getLogger(__name__)

_client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))


async def ask_gpt(
    history: list[dict],
    points: int,
    user_message: str,
    mode: str,
    level: str,
) -> tuple[str, list[dict], int]:
    """
    GPT-ga so'rov yuboradi.

    Returns:
        (reply_text, updated_history, updated_points)
    """
    mode_prompt = MODE_SYSTEM_PROMPTS.get(mode, "").format(level=level)
    system = SYSTEM_PROMPT + "\n\n" + mode_prompt

    # Oxirgi N ta xabar + yangi xabar
    trimmed = history[-GPT_HISTORY_WINDOW:]
    messages = [{"role": "system", "content": system}]
    messages += trimmed
    messages.append({"role": "user", "content": user_message})

    response = await _client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        temperature=0.7,
        max_tokens=600,
    )
    reply: str = response.choices[0].message.content

    # Tarixni yangilash
    history = history + [
        {"role": "user",      "content": user_message},
        {"role": "assistant", "content": reply},
    ]
    if len(history) > MAX_HISTORY:
        history = history[-MAX_HISTORY:]

    points += POINTS_PER_MESSAGE
    return reply, history, points