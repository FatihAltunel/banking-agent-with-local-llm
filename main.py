import logging
from agent.agent import run_agent
from agent.llm import LLMError
from agent import config   
from agent.db import DatabaseError

logging.basicConfig(format="[%(name)s] %(message)s")
logging.getLogger("agent").setLevel(logging.INFO)

CUSTOMER_ID = "1001"   # gerçek sistemde oturumdan gelir

def main() ->None:
    history: list[dict] = [] 
    print("Kart destek asistanına hoş geldiniz. Sorularınızı sorabilirsiniz. Çıkmak için 'exit' yazın.")

    while True:
        text = input("Sen: ").strip()  
        if text.lower() == "exit":
            print("Asistan: Görüşmek üzere!")
            break
        if not text:
            print("Asistan: Lütfen bir soru girin.")
            continue
        if len(text) > config.MAX_INPUT_CHARS:
            print(f"Asistan: Girdiğiniz metin çok uzun. Lütfen {config.MAX_INPUT_CHARS} karakterden kısa bir soru girin.")
            continue

        user_message = {"role": "user", "content": text}
        try:
            result = run_agent(history, text, CUSTOMER_ID)
        except LLMError as e:
            print(f"Asistan: Bir hata oluştu: {e}")
            continue
        except DatabaseError: #Mesajı kod yazınca hem ikinci model isteğini beklemeyiz hem de model bir neden uyduramaz
            print("Asistan: Şu an kart bilgilerinize ulaşamıyorum. Lütfen biraz sonra tekrar deneyin.")
            continue

        print("Asistan:", result.answer)
        history.append(user_message)
        history.append({"role": "assistant", "content": result.history_text})
        history = history[-config.MAX_HISTORY_TURNS*2:] #Her turda kullanıcı ve asistan mesajları vardır, bu yüzden 2 ile çarpılır.

if __name__ == "__main__": # Dosya doğrudan çalıştırılırsa main() çağrılır, import edilirse çağrılmaz
    main()