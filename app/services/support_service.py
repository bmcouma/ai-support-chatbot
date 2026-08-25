from app.memory.session_store import get_session, append_message
from app.services.llm import generate_response
from app.core.config import settings
from app.core.logger import logger

# ─────────────────────────────────────────────
# FAQ Knowledge Base
# Keyword-based matching. Designed to be swappable with embedding-based
# semantic retrieval (e.g. sentence-transformers) without changing the
# match_faq() signature.
# ─────────────────────────────────────────────
FAQ: dict[str, str] = {
    "refund": (
        "Refunds are processed within 5 to 7 business days to your original payment method. "
        "If your refund hasn't arrived after 7 days, please share your order ID and we'll investigate."
    ),
    "shipping": (
        "Standard shipping takes 3 to 5 business days. Express shipping (1 to 2 days) is available at checkout. "
        "Free shipping applies to orders over $50."
    ),
    "cancel": (
        "Orders can be cancelled within 24 hours of placement. After that, they enter fulfillment and cannot be cancelled. "
        "Please share your order ID so we can check the status."
    ),
    "track": (
        "You can track your order using the link in your confirmation email. "
        "Alternatively, share your order ID here and I'll pull up the latest status for you."
    ),
    "return": (
        "Returns are accepted within 30 days of delivery. Items must be unused and in original packaging. "
        "To start a return, share your order ID and we'll send you a prepaid label."
    ),
    "payment": (
        "We accept Visa, Mastercard, PayPal, and Apple Pay. "
        "All transactions are secured with 256-bit SSL encryption."
    ),
    "discount": (
        "Current promotions are listed on our homepage. You can also subscribe to our newsletter for exclusive codes. "
        "Discount codes are applied at checkout."
    ),
    "hours": (
        "Our human support team is available Monday to Friday, 9 AM to 6 PM EST. "
        "Outside those hours, I'm here to help 24/7."
    ),
    "order": (
        "You can track your order using the link in your confirmation email. "
        "Alternatively, share your order ID here and I'll pull up the latest status for you."
    ),
}

# ─────────────────────────────────────────────
# Frustration Signal Detection
# ─────────────────────────────────────────────
FRUSTRATION_KEYWORDS: list[str] = [
    "not working",
    "still",
    "again",
    "useless",
    "frustrated",
    "no help",
    "same issue",
    "terrible",
    "ridiculous",
    "unacceptable",
    "waste of time",
    "doesn't work",
    "you don't understand",
]


def match_faq(message: str) -> str | None:
    """
    Check if the user message matches an FAQ entry.
    Returns the FAQ answer if matched, None otherwise.

    Current: keyword matching (O(n) over FAQ keys).
    Upgrade path: replace with cosine similarity over sentence embeddings.
    """
    normalized = message.lower().strip()
    matches = [(key, answer) for key, answer in FAQ.items() if key in normalized]
    if not matches:
        return None
    # If multiple matches, return the first (most specific keyword wins by dict order)
    return matches[0][1]


def check_escalation(session: dict, message: str) -> bool:
    """
    Determine whether the conversation should escalate to a human agent.
    Escalation triggers when:
    - attempts >= threshold AND
    - either frustration keywords are detected OR the intent is repeating
    """
    message_lower = message.lower()

    if any(kw in message_lower for kw in FRUSTRATION_KEYWORDS):
        session["frustration_signals"] += 1
        logger.info(f"Frustration signal detected. Total signals: {session['frustration_signals']}")

    attempts_exceeded = session["attempts"] >= settings.ESCALATION_ATTEMPT_THRESHOLD
    frustration_triggered = session["frustration_signals"] >= settings.FRUSTRATION_SIGNAL_THRESHOLD
    intent_repeating = (
        session.get("last_intent") is not None
        and session.get("last_intent") == session.get("prev_intent")
    )

    return attempts_exceeded and (frustration_triggered or intent_repeating)


async def handle_message(session_id: str, message: str) -> dict:
    """
    Central support logic handler.

    Flow:
    1. Check FAQ shortcut (no LLM call needed)
    2. Check escalation condition
    3. Call LLM with full session history
    4. Update session metadata
    5. Return structured response
    """
    logger.info(f"Session [{session_id}] — Incoming: {message[:80]}")

    session = get_session(session_id)

    # ── Step 1: FAQ Shortcut ──
    faq_answer = match_faq(message)
    if faq_answer:
        logger.info(f"Session [{session_id}] — FAQ match returned, LLM call skipped")
        return {
            "reply": faq_answer,
            "status": "success",
            "escalation": False,
        }

    # ── Step 2: Escalation Check ──
    if check_escalation(session, message):
        escalation_reply = (
            "I'm sorry I haven't been able to fully resolve this for you. "
            "I'd like to connect you with one of our human support agents. "
            "Could you please share your email address so they can follow up with you directly?"
        )
        logger.info(f"Session [{session_id}] — Escalation triggered")
        return {
            "reply": escalation_reply,
            "status": "success",
            "escalation": True,
        }

    # ── Step 3: Update session metadata ──
    session["prev_intent"] = session.get("last_intent")
    session["last_intent"] = message[:60]  # Store intent fingerprint
    session["attempts"] += 1

    # ── Step 4: Call LLM ──
    append_message(session_id, "user", message)
    reply = await generate_response(session["history"])
    append_message(session_id, "assistant", reply)

    logger.info(f"Session [{session_id}] — LLM response delivered. Attempt #{session['attempts']}")

    return {
        "reply": reply,
        "status": "success",
        "escalation": False,
    }
