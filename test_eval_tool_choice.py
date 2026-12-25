"""is_correct fonksiyonunu sahte model mesajlarıyla test eder."""
from types import SimpleNamespace

from eval_tool_choice import is_correct


def make_message(*calls):
    """Her çağrı (tool adı, parametreler) çiftidir. Çağrı verilmezse model tool istememiş olur."""
    tool_calls = [
        SimpleNamespace(function=SimpleNamespace(name=name, arguments=arguments))
        for name, arguments in calls
    ]
    return SimpleNamespace(content="", tool_calls=tool_calls or None)


# Tool seçimi

def test_correct_tool_without_arguments_is_accepted():
    message = make_message(("get_card_limit", {}))
    assert is_correct(message, "get_card_limit", {}) is True


def test_wrong_tool_is_rejected():
    message = make_message(("get_card_status", {}))
    assert is_correct(message, "get_card_limit", {}) is False


def test_missing_tool_call_is_rejected():
    assert is_correct(make_message(), "get_card_limit", {}) is False


def test_two_tool_calls_are_rejected():
    message = make_message(("get_card_limit", {}), ("get_card_status", {}))
    assert is_correct(message, "get_card_limit", {}) is False


def test_no_tool_call_is_accepted_when_none_expected():
    assert is_correct(make_message(), None, {}) is True


def test_unnecessary_tool_call_is_rejected():
    message = make_message(("get_card_limit", {}))
    assert is_correct(message, None, {}) is False


# Parametreler

def test_correct_argument_is_accepted():
    message = make_message(("get_spending_summary", {"period": "this_month"}))
    assert is_correct(message, "get_spending_summary", {"period": "this_month"}) is True


def test_wrong_argument_is_rejected():
    message = make_message(("get_spending_summary", {"period": "all"}))
    assert is_correct(message, "get_spending_summary", {"period": "this_month"}) is False


def test_missing_argument_is_rejected():
    message = make_message(("get_spending_summary", {}))
    assert is_correct(message, "get_spending_summary", {"period": "this_month"}) is False


def test_second_argument_is_also_checked():
    message = make_message(("get_transactions", {"period": "last_month", "merchant": "Şirin Gıda"}))
    expected = {"period": "last_month", "merchant": "Köşe Kahve"}
    assert is_correct(message, "get_transactions", expected) is False


# get_transactions: dönem beklenmiyorsa sadece "all" veya hiç göndermemek doğrudur

def test_transactions_without_period_is_accepted():
    message = make_message(("get_transactions", {}))
    assert is_correct(message, "get_transactions", {}) is True


def test_transactions_with_unasked_period_is_rejected():
    message = make_message(("get_transactions", {"period": "this_month"}))
    assert is_correct(message, "get_transactions", {}) is False
