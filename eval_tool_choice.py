from agent.llm import chat
from agent.tools import TOOLS

RUNS = 10

ASK = {"role": "user", "content": "Kart limitim ne kadar?"}
MASKED = {
    "role": "assistant",
    "content": "Kredi kartınızın limiti *** TL'dir. Mevcut borcunuz *** TL ve kullanılabilecek limitiniz *** TL'dir.",
}
NEUTRAL = {"role": "assistant", "content": "Kart bilgileriniz ekranda gösterildi."}
REMINDER = "\n\n(Not: Limit, borç veya harcama tutarı gerekiyorsa şimdi get_card_limit tool'unu çağır.)"

VARIANTS = {
    "B: şimdiki hâl": ([ASK, MASKED], ""),
    "D: nötr cevap": ([ASK, NEUTRAL], ""),
    "E: hatırlatma notu": ([ASK, MASKED], REMINDER),
}

# soru -> tool çağrılmalı mı?
QUESTIONS = {
    "Ne kadar harcayabilirim?": True,
    "Teşekkürler, iyi günler": False,
}

for name, (history, suffix) in VARIANTS.items():
    for text, should_call in QUESTIONS.items():
        success = 0
        wrong_example = None
        for _ in range(RUNS):
            message = chat([*history, {"role": "user", "content": text + suffix}], TOOLS)
            if bool(message.tool_calls) == should_call:
                success += 1
            else:
                wrong_example = message.content or "(tool istedi)"
        print(f"{name} | {text}: {success}/{RUNS}")
        if wrong_example:
            print("   yanlış örnek:", wrong_example)