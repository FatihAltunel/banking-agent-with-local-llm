import logging

from agent.llm import chat, LLMError
from agent import config
from agent.tools import TOOLS, run_tool

logger = logging.getLogger(__name__)

DATA_SHOWN = "İstenen bilgiler ekranda gösterildi."


def run_agent(history: list[dict], text: str, customer_id: str) -> tuple[str, str]:
    """Döndürür: (ekrana yazılacak cevap, geçmişe yazılacak cevap)"""
    messages = [*history, {"role": "user", "content": text}]
    data_shown = False

    for _ in range(config.MAX_TOOL_ROUNDS):
        message = chat(messages, TOOLS)
        if not message.tool_calls:
            history_text = DATA_SHOWN if data_shown else message.content
            return message.content, history_text

        messages.append(message)
        for call in message.tool_calls:
            name = call.function.name
            logger.info("tool istendi: %r", name)
            result = run_tool(name, call.function.arguments, customer_id)
            is_error = '"error"' in result
            logger.info("tool sonucu: %s", "hata" if is_error else "başarılı")
            if not is_error:
                data_shown = True
            messages.append({"role": "tool", "tool_name": name, "content": result})

    raise LLMError("Tool call limit reached.")