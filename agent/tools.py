import json
from decimal import Decimal
from agent.db import fetch_all

_CARD_LIMIT_SQL = """
    SELECT limit_tl, debt_tl, limit_tl - debt_tl AS available_tl
    FROM cards
    WHERE customer_id = %s AND status = 'active'
"""

def get_card_limit(customer_id: str) -> dict:
    rows = fetch_all(_CARD_LIMIT_SQL, (customer_id,))
    if not rows:
        return {"error": "Kart bulunamadı."}

    return {"customer_id": customer_id, **rows[0]}


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_card_limit",
            "description": (
                "Giriş yapmış müşterinin kredi kartı limitini, güncel borcunu "
                "ve kullanılabilir limitini TL olarak getirir."
            ),
            "parameters": {"type": "object", "properties": {}},
        },
    }
]

_TOOL_FUNCTIONS = {
    "get_card_limit": get_card_limit,
}


def _to_json(value: object) -> int | str:
    """json.dumps'ın tanımadığı tipleri çevirir."""
    if isinstance(value, Decimal):
        return int(value) if value == int(value) else str(value)
    raise TypeError(f"JSON'a çevrilemeyen tip: {type(value).__name__}")

def run_tool(name: str, customer_id: str) -> str:
    function = _TOOL_FUNCTIONS.get(name)
    if function is None:
        result = {"error": "Böyle bir tool yok."}
    else:
        result = function(customer_id)

    return json.dumps(result, ensure_ascii=False, default=_to_json)