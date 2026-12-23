import logging
from agent.llm import chat, LLMError

logging.basicConfig(format="[%(name)s] %(message)s")
logging.getLogger("agent").setLevel(logging.INFO)

try:
    response = chat([{"role": "user", "content": "Kart Limitim Ne Kadar?"}])
    print("LLM Response:", response)
except LLMError as e:
    print("Error:", str(e))