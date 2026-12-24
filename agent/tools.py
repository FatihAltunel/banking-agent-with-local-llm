import json
from decimal import Decimal
from agent.db import fetch_all
from agent.periods import PERIODS, format_date, period_range

_CARD_LIMIT_SQL = """
    SELECT status, limit_tl, debt_tl, limit_tl - debt_tl AS available_tl
    FROM cards
    WHERE customer_id = %s
"""
_CARD_STATUS_SQL = """
    SELECT last4, status
    FROM cards
    WHERE customer_id = %s
"""

_STATUS_LABELS = {"active": "açık", "closed": "kapalı"}

_SPENDING_SQL = """
    SELECT t.category,
           sum(CASE WHEN t.type = 'refund' THEN -t.amount_tl ELSE t.amount_tl END) AS total_tl
    FROM transactions t
    JOIN cards c ON c.id = t.card_id
    WHERE c.customer_id = %(customer_id)s
      AND t.type IN ('purchase', 'refund')
      AND (%(start)s::timestamptz IS NULL OR t.occurred_at >= %(start)s::timestamptz)
      AND (%(end)s::timestamptz IS NULL OR t.occurred_at < %(end)s::timestamptz)
    GROUP BY t.category
    ORDER BY total_tl DESC
"""

_TRANSACTIONS_SQL = """
    SELECT t.occurred_at, t.merchant, t.type, t.amount_tl
    FROM transactions t
    JOIN cards c ON c.id = t.card_id
    WHERE c.customer_id = %(customer_id)s
      AND (%(start)s::timestamptz IS NULL OR t.occurred_at >= %(start)s::timestamptz)
      AND (%(end)s::timestamptz IS NULL OR t.occurred_at < %(end)s::timestamptz)
      AND strpos(lower(t.merchant), lower(%(merchant)s::text)) > 0
    ORDER BY t.occurred_at DESC
    LIMIT 10
"""

_TYPE_LABELS = {"purchase": "harcama", "refund": "iade", "payment": "borç ödemesi"}


#modele verilecek tool listesi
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
        
    },
    {
        "type": "function",
        "function": {
            "name": "get_card_status",
            "description": (
                "Giriş yapmış müşterinin kartının açık mı kapalı mı olduğunu "
                "ve kart numarasının son 4 hanesini getirir. Limit ve borç bilgisi vermez."
            ),
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_spending_summary",
            "description": (
                "Giriş yapmış müşterinin seçilen dönemde yaptığı toplam harcamayı "
                "ve kategorilere göre dağılımını getirir. Kalan limiti vermez."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "period": {
                        "type": "string",
                        "enum": PERIODS,
                        "description": (
                            "this_month: bu ay, last_month: geçen ay, "
                            "last_30_days: son 30 gün, all: tüm zamanlar"
                        ),
                    }
                },
                "required": ["period"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_transactions",
            "description": (
                "Giriş yapmış müşterinin en yeni kart işlemlerini tarih, iş yeri ve tutarıyla "
                "tek tek listeler, en fazla 10 işlem. Toplam harcamayı vermez."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "period": {
                        "type": "string",
                        "enum": PERIODS,
                        "description": (
                            "this_month: bu ay, last_month: geçen ay, last_30_days: son 30 gün, "
                            "all: tüm zamanlar. Kullanıcı dönem söylemezse all."
                        ),
                    },
                    "merchant": {
                        "type": "string",
                        "description": "İş yeri adı. Sadece kullanıcı bir iş yeri söylerse gönder.",
                    },
                },
            },
        },
    },
]


def get_card_limit(customer_id: str) -> dict:
    rows = fetch_all(_CARD_LIMIT_SQL, (customer_id,))
    if not rows:
        return {"error": "Kart bulunamadı."}

    card = rows[0]
    if card["status"] != "active":
        return {"error": "Kart kapalı olduğu için limit ve borç bilgisi gösterilemiyor."}

    return {
        "customer_id": customer_id,
        "limit_tl": card["limit_tl"],
        "debt_tl": card["debt_tl"],
        "available_tl": card["available_tl"],
    }

def get_card_status(customer_id: str) ->dict:
    rows= fetch_all(_CARD_STATUS_SQL, (customer_id,))
    if not rows:
        return {"error": "Kart bulunamadı."}

    card = rows[0]
    return {
        "customer_id": customer_id,
        "last4": card["last4"],
        "status": _STATUS_LABELS.get(card["status"], "bilinmiyor"),
    }

#Diğer tool'lar için ön kontrol: kart yoksa veya kapalıysa hata, açıksa None döndürür (get_card_status ise durumu müşteriye cevap olarak verir).
def _card_error(customer_id: str) -> dict | None:
    """Kart yoksa veya kapalıysa hata sonucu, sorun yoksa None döndürür."""
    rows = fetch_all(_CARD_STATUS_SQL, (customer_id,))
    if not rows:
        return {"error": "Kart bulunamadı."}
    if rows[0]["status"] != "active":
        return {"error": "Kart kapalı olduğu için işlem bilgisi gösterilemiyor."}
    return None


def get_spending_summary(customer_id: str, period: str = "this_month") -> dict:
    if period not in PERIODS:
        return {"error": f"Geçersiz period. Seçenekler: {', '.join(PERIODS)}"}
    
    error = _card_error(customer_id)
    if error:
        return error

    start, end = period_range(period)
    rows = fetch_all(_SPENDING_SQL, {"customer_id": customer_id, "start": start, "end": end})

    return {
        "customer_id": customer_id,
        "period": period,
        "total_tl": sum(row["total_tl"] for row in rows),
        "categories": rows,
    }

def get_transactions(customer_id: str, period: str = "all", merchant: str = "") -> dict:
    if period not in PERIODS:
        return {"error": f"Geçersiz period. Seçenekler: {', '.join(PERIODS)}"}
    if not isinstance(merchant, str) or len(merchant) > 50:
        return {"error": "Geçersiz merchant. En fazla 50 karakterlik bir metin olmalı."}

    error = _card_error(customer_id)
    if error:
        return error

    start, end = period_range(period)
    rows = fetch_all(
        _TRANSACTIONS_SQL,
        {"customer_id": customer_id, "start": start, "end": end, "merchant": merchant.strip()},
    )

    return {
        "customer_id": customer_id,
        "period": period,
        "transactions": [
            {
                "date": format_date(row["occurred_at"]),
                "merchant": row["merchant"],
                "type": _TYPE_LABELS[row["type"]],
                "amount_tl": row["amount_tl"],
            }
            for row in rows
        ],
    }

def _to_json(value: object) -> int | str:
    """json.dumps'ın tanımadığı tipleri çevirir."""
    if isinstance(value, Decimal):
        return int(value) if value == int(value) else str(value)
    raise TypeError(f"JSON'a çevrilemeyen tip: {type(value).__name__}")

def run_tool(name: str, arguments: dict, customer_id: str) -> str:
    function = _TOOL_FUNCTIONS.get(name)
    if function is None:
        result = {"error": "Böyle bir tool yok."}
    else:
        allowed = _TOOL_ARGUMENTS[name]
        safe_arguments = {key: value for key, value in arguments.items() if key in allowed}
        result = function(customer_id, **safe_arguments)

    return json.dumps(result, ensure_ascii=False, default=_to_json)

#modelden çağrılacak fonksiyonlar dictionary'si
_TOOL_FUNCTIONS = { 
    "get_card_limit": get_card_limit,
    "get_card_status": get_card_status,
    "get_spending_summary": get_spending_summary,
    "get_transactions": get_transactions,
}

_TOOL_ARGUMENTS = {
    "get_card_limit": [],
    "get_card_status": [],
    "get_spending_summary": ["period"],
    "get_transactions": ["period", "merchant"],
}