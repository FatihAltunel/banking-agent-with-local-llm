import logging
from agent.llm import chat, LLMError
from agent import config   

logging.basicConfig(format="[%(name)s] %(message)s")
logging.getLogger("agent").setLevel(logging.INFO)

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
            answer=chat([*history, user_message])
        except LLMError as e:
            print(f"Asistan: Bir hata oluştu: {e}")
            continue

        print("Asistan:", answer)
        history.append(user_message)
        history.append({"role": "assistant", "content": answer})
        history = history[-config.MAX_HISTORY_TURNS*2:] #Her turda kullanıcı ve asistan mesajları vardır, bu yüzden 2 ile çarpılır.

if __name__ == "__main__": # Dosya doğrudan çalıştırılırsa main() çağrılır, import edilirse çağrılmaz
    main()