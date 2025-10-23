import os
from typing import Generator, List, Dict

from openai import OpenAI


class LLMClient:
    """
    使用 OpenAI 官方 Python SDK 调用大模型。（伪代码APIkey不填）
    """

    def __init__(self) -> None:
        # OpenAI() 默认从环境读取 OPENAI_API_KEY；如果未设置，调用时会报错
        api_key = os.getenv("OPENAI_API_KEY", None)
        self.client = OpenAI(api_key=api_key) if api_key else OpenAI()
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    # ---- 内部通用封装 ----
    def _chat(self, messages: List[Dict[str, str]]) -> str:
        resp = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0,
        )
        return resp.choices[0].message.content or ""

    def _stream_chat(self, messages: List[Dict[str, str]]) -> Generator[str, None, None]:
        stream = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0,
            stream=True,
        )
        for chunk in stream:
            # chat.completions 的流式返回为 delta.content
            delta = chunk.choices[0].delta
            if delta and delta.content:
                yield delta.content

    # ---- 功能实现：翻译/总结 ----
    def translate_zh_en(self, text: str) -> str:
        messages = [
            {"role": "system", "content": "You are a professional translator. Translate Chinese to natural English. Output only the translation."},
            {"role": "user", "content": text},
        ]
        return self._chat(messages)

    def translate_en_zh(self, text: str) -> str:
        messages = [
            {"role": "system", "content": "You are a professional translator. Translate English to natural Simplified Chinese. Output only the translation."},
            {"role": "user", "content": text},
        ]
        return self._chat(messages)

    def summarize(self, text: str) -> str:
        messages = [
            {"role": "system", "content": "You are a helpful assistant. Summarize the user content concisely in Chinese within 50-150 characters, focusing on key points."},
            {"role": "user", "content": text},
        ]
        return self._chat(messages)

    def stream_translate_zh_en(self, text: str) -> Generator[str, None, None]:
        messages = [
            {"role": "system", "content": "You are a professional translator. Translate Chinese to natural English. Output only the translation."},
            {"role": "user", "content": text},
        ]
        yield from self._stream_chat(messages)

    def stream_translate_en_zh(self, text: str) -> Generator[str, None, None]:
        messages = [
            {"role": "system", "content": "You are a professional translator. Translate English to natural Simplified Chinese. Output only the translation."},
            {"role": "user", "content": text},
        ]
        yield from self._stream_chat(messages)

    def stream_summarize(self, text: str) -> Generator[str, None, None]:
        messages = [
            {"role": "system", "content": "You are a helpful assistant. Summarize the user content concisely in Chinese within 50-150 characters, focusing on key points."},
            {"role": "user", "content": text},
        ]
        yield from self._stream_chat(messages)


llm_client = LLMClient()