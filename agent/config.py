OLLAMA_HOST = "http://127.0.0.1:11434" #lokalde ollamanın çalıştığı adres.
TIMEOUT_SECONDS = 120
MODEL = "qwen3.5:4b"
NUM_CTX = 4096
TEMPERATURE = 0.2

SYSTEM_PROMPT = """Sen bir bankanın kredi kartı destek asistanısın.
Türkçe, en fazla 3 cümle ve net cevap ver.
Şu an müşteri verilerine erişimin yok.
Limit, borç veya işlem bilgisi uydurma."""