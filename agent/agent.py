import logging
from dataclasses import dataclass
from agent.llm import chat, LLMError
from agent import config
from agent.tools import TOOLS, run_tool

logger = logging.getLogger(__name__)

DATA_SHOWN = "İstenen bilgiler ekranda gösterildi."

@dataclass(frozen=True)
class ToolCall:
    name: str
    arguments: dict
    result: str #run_tool'un döndürdüğü JSON metni.

@dataclass(frozen=True)
class AgentResult:
    answer: str
    history_text: str
    tool_calls: list[ToolCall] #Çağrı yoksa boş liste.


def run_agent(history: list[dict], text: str, customer_id: str) -> AgentResult:
    """Bir kullanıcı mesajını yanıtlar. Cevabı, geçmişe yazılacak metni ve tool çağrılarını döndürür."""
    messages = [*history, {"role": "user", "content": text}]
    data_shown = False
    tool_calls = []
    for _ in range(config.MAX_TOOL_ROUNDS):
        message = chat(messages, TOOLS)
        if not message.tool_calls:
            history_text = DATA_SHOWN if data_shown else message.content
            return AgentResult(answer=message.content, history_text=history_text, tool_calls=tool_calls)

        messages.append(message)
        for call in message.tool_calls:
            name = call.function.name
            logger.info("tool istendi: %r", name)
            result = run_tool(name, call.function.arguments, customer_id)
            tool_calls.append(ToolCall(name=name, arguments=call.function.arguments, result=result))
            is_error = '"error"' in result
            logger.info("tool sonucu: %s", "hata" if is_error else "başarılı")
            if not is_error:
                data_shown = True
            messages.append({"role": "tool", "tool_name": name, "content": result})

    raise LLMError("Tool call limit reached.")