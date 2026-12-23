import logging
import ollama
import httpx # C#'taki HttpClient'ın karşılığı.
from agent import config

class LLMError(Exception):
    """Custom exception for LLM errors."""

logger = logging.getLogger(__name__)
_client = ollama.Client(host=config.OLLAMA_HOST, timeout=config.TIMEOUT_SECONDS)

def _log_metrics(response) -> None:
    total = (response.total_duration or 0) / 1e9
    load = (response.load_duration or 0) / 1e9
    prompt_time = (response.prompt_eval_duration or 0) / 1e9
    answer_time = (response.eval_duration or 0) / 1e9
    prompt_tokens = response.prompt_eval_count or 0
    answer_tokens = response.eval_count or 0
    speed = answer_tokens / answer_time if answer_time else 0

    logger.info(
        "toplam=%.1fs yükleme=%.1fs | prompt=%d token, %.1fs | cevap=%d token, %.1fs, %.1f token/s | bitiş=%s",
        total, load, prompt_tokens, prompt_time,
        answer_tokens, answer_time, speed, response.done_reason,
    )


def chat(messages: list, tools: list[dict]) -> ollama.Message:
    full_messages = [{"role":"system","content":config.SYSTEM_PROMPT}, *messages]

    try:
        response = _client.chat(
            model=config.MODEL,
            messages=full_messages,
            tools=tools,
            think=False, # think, istekte düşünmeyi açar ya da kapatır. thinking ise modelin düşünme metnidir. 
            options={
                "num_ctx": config.NUM_CTX, 
                "temperature": config.TEMPERATURE,
            },
        )
    except ConnectionError as e:
        raise LLMError("Connection error while communicating with the LLM.") from e
    except httpx.TimeoutException as e:
        raise LLMError("Request to the LLM timed out.") from e
    except ollama.ResponseError as e:
        raise LLMError(f"LLM returned an error: {e}") from e
    
    _log_metrics(response)
    message = response.message
    if not message.content and not message.tool_calls:
        raise LLMError("LLM returned an empty response.")
    return message #message, modelin verdiği cevaptır. content ve tool_calls içerir. content, modelin verdiği cevaptır. tool_calls, modelin çağırdığı tool'ların listesidir.

