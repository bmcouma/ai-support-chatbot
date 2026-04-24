"""
Basic test suite for the AI Customer Support Backend.
Run with: pytest tests/ -v
"""

import pytest
from app.services.support_service import match_faq, check_escalation, FRUSTRATION_KEYWORDS
from app.memory.session_store import get_session, append_message, clear_session


# ── FAQ Matching Tests ──

def test_faq_match_refund():
    result = match_faq("I want a refund please")
    assert result is not None
    assert "business days" in result.lower()


def test_faq_match_shipping():
    result = match_faq("How long does shipping take?")
    assert result is not None
    assert "shipping" in result.lower()


def test_faq_match_returns():
    result = match_faq("What is your return policy?")
    assert result is not None
    assert "30 days" in result.lower()


def test_faq_no_match():
    result = match_faq("Hello there, how are you?")
    assert result is None


def test_faq_case_insensitive():
    result = match_faq("REFUND my order NOW")
    assert result is not None


# ── Escalation Logic Tests ──

def test_no_escalation_fresh_session():
    session = get_session("test_escalation_fresh")
    should_escalate = check_escalation(session, "Where is my order?")
    assert should_escalate is False
    clear_session("test_escalation_fresh")


def test_escalation_on_frustration_after_attempts():
    session = get_session("test_escalation_trigger")
    session["attempts"] = 2
    session["last_intent"] = "order issue"
    should_escalate = check_escalation(session, "This is useless, still not working")
    assert should_escalate is True
    clear_session("test_escalation_trigger")


def test_no_escalation_below_threshold():
    session = get_session("test_no_escalate")
    session["attempts"] = 1
    should_escalate = check_escalation(session, "not working")
    assert should_escalate is False
    clear_session("test_no_escalate")


# ── Session Store Tests ──

def test_session_created_on_first_access():
    session = get_session("test_new_session")
    assert session["attempts"] == 0
    assert session["history"] == []
    clear_session("test_new_session")


def test_message_appended_to_history():
    append_message("test_history", "user", "Hello")
    session = get_session("test_history")
    assert len(session["history"]) == 1
    assert session["history"][0]["role"] == "user"
    clear_session("test_history")


def test_session_cleared():
    get_session("test_clear")
    result = clear_session("test_clear")
    assert result is True


def test_clear_nonexistent_session():
    result = clear_session("does_not_exist_xyz")
    assert result is False


def test_history_enforces_max_length():
    from app.core.config import settings
    session_id = "test_max_history"
    for i in range(settings.MAX_HISTORY + 5):
        append_message(session_id, "user", f"Message {i}")
    session = get_session(session_id)
    assert len(session["history"]) <= settings.MAX_HISTORY
    clear_session(session_id)
