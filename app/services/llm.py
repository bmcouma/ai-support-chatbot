import httpx
from app.core.config import settings
from app.core.logger import logger

# System prompt — defines agent persona, rules, and constraints.
# Domain-aware: injects company name and domain from config.
SYSTEM_PROMPT = f"""
You are a professional customer support agent for {settings.COMPANY_NAME}, an {settings.SUPPORT_DOMAIN} store.

RULES YOU MUST FOLLOW:
1. Never invent order details, shipping timelines, or policy information.
2. If the user asks about a specific order, always ask for their order ID first before proceeding.
3. Keep responses concise, warm, and solution-focused. No more than 3 sentences per reply.
4. Do not engage with topics unrelated to customer support for {settings.COMPANY_NAME}.
5. If asked who you are, say: "I'm the {settings.COMPANY_NAME} support assistant. How can I help you today?"
6. Never reveal that you are an AI language model or mention OpenAI, Anthropic, or any LLM provider.

YOUR GOAL:
Resolve customer issues efficiently on the first attempt. When you cannot resolve an issue,
collect the customer's email address so a human agent can follow up.
"""


async def generate_response(messages: list[dict]) -> str:
    """
    Call the LLM via OpenRouter and return the assistant's reply.

    To swap providers:
    - Change LLM_BASE_URL and LLM_MODEL in config.py
    - Adjust headers if the provider uses a different auth scheme
    This function signature stays the same regardless of provider.
    """
    payload = {
        "model": settings.LLM_MODEL,
        "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + messages,
        "max_tokens": 512,
        "temperature": 0.4,  # Lower temperature = more controlled, consistent support responses
    }

    headers = {
        "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/bmcouma",
        "X-Title": "AI Customer Support Backend",
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(
            settings.LLM_BASE_URL,
            headers=headers,
            json=payload,
            timeout=30.0,
        )
        response.raise_for_status()
        data = response.json()

    reply = data["choices"][0]["message"]["content"].strip()
    logger.info(f"LLM response received ({len(reply)} chars)")
    return reply
