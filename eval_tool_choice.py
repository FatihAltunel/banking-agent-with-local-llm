from agent.agent import DATA_SHOWN
from agent.llm import chat
from agent.tools import TOOLS

RUNS = 5

HISTORY = [
    {"role": "user", "content": "Kart limitim ne kadar?"},
    {"role": "assistant", "content": DATA_SHOWN},
]

# (soru, beklenen tool, beklenen parametreler)
CASES = [
    ("Limitim ne kadar?", "get_card_limit", {}),
    ("Ne kadar harcayabilirim?", "get_card_limit", {}),
    ("Borcum ne kadar?", "get_card_limit", {}),
    ("Kartım açık mı?", "get_card_status", {}),
    ("Kartımın son 4 hanesi ne?", "get_card_status", {}),
    ("Bu ay ne kadar harcadım?", "get_spending_summary", {"period": "this_month"}),
    ("Geçen ay en çok hangi kategoriye harcadım?", "get_spending_summary", {"period": "last_month"}),
    ("Son işlemlerim neler?", "get_transactions", {}),
    ("Geçen ayki işlemlerimi listele", "get_transactions", {"period": "last_month"}),
    ("Köşe Kahve'deki işlemlerimi göster", "get_transactions", {"merchant": "Köşe Kahve"}),
    ("Merhaba", None, {}),
    ("Teşekkürler, iyi günler", None, {}),
]


def is_correct(message, tool_name: str | None, arguments: dict) -> bool:
    if not message.tool_calls:
        return tool_name is None
    call = message.tool_calls[0].function
    if call.name == "get_transactions" and "period" not in arguments and "merchant" not in arguments:
        return call.arguments.get("period", "all") == "all"
    return all(call.arguments.get(key) == value for key, value in arguments.items())


total = 0
for question, tool_name, arguments in CASES:
    success = 0
    wrong_example = None
    for _ in range(RUNS):
        message = chat([*HISTORY, {"role": "user", "content": question}], TOOLS)
        if is_correct(message, tool_name, arguments):
            success += 1
        elif message.tool_calls:
            call = message.tool_calls[0].function
            wrong_example = f"{call.name} {dict(call.arguments)}"
        else:
            wrong_example = message.content
    total += success
    print(f"{success}/{RUNS}  {question}")
    if wrong_example:
        print("      yanlış örnek:", wrong_example)

print(f"\nTOPLAM: {total}/{len(CASES) * RUNS}")