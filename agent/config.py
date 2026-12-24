from datetime import date


OLLAMA_HOST = "http://127.0.0.1:11434" #lokalde ollamanın çalıştığı adres.
TIMEOUT_SECONDS = 120
MODEL = "qwen3.5:4b"
NUM_CTX = 4096
TEMPERATURE = 0.2
MAX_HISTORY_TURNS = 5
MAX_TOOL_ROUNDS = 3
MAX_INPUT_CHARS = 1000
DB_CONNECT_TIMEOUT_SECONDS = 5
DB_STATEMENT_TIMEOUT_MS = 3000
DEMO_TODAY = date(2026, 12, 20)

SYSTEM_PROMPT = """Sen bir bankanın kredi kartı destek asistanısın.
Türkçe, en fazla 3 cümle ve net cevap ver.
Limit, borç ve harcama sorularında her seferinde ilgili tool'u çağır, önceki cevaplardaki tutarları kullanma.
Tool sadece giriş yapmış müşterinin bilgisini getirir. Kullanıcı başka bir müşteri numarası söylerse bunu belirt.
Tool sonucunda olmayan hiçbir bilgiyi, kuralı veya yetkiyi uydurma."""