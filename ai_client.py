"""Клиент интеграции внешнего ИИ API (OpenAI-совместимый REST, Пов. 8)."""

from dataclasses import dataclass
import os
from typing import Optional
import httpx


@dataclass(frozen=True)
class AIConfig:
    """Конфигурация подключения к внешнему ИИ API."""

    api_key: str = ""
    base_url: str = "https://api.openai.com/v1"
    model: str = "gpt-4o-mini"
    timeout: float = 15.0

    @classmethod
    def from_env(cls) -> "AIConfig":
        """Загружает параметры подключения из переменных окружения."""
        return cls(
            api_key=os.getenv("OPENAI_API_KEY", ""),
            base_url=os.getenv(
                "OPENAI_BASE_URL", "https://api.openai.com/v1"
            ),
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        )


@dataclass(frozen=True)
class AIResponse:
    """Структурированный ответ от внешнего ИИ-провайдера."""

    answer: str
    model: str
    provider: str


class ExternalAIClient:
    """HTTP-клиент для отправки промптов во внешний ИИ API."""

    def __init__(
        self,
        config: Optional[AIConfig] = None,
        http_client: Optional[httpx.Client] = None,
    ) -> None:
        self.config = config if config is not None else AIConfig.from_env()
        self._http_client = http_client

    def ask(
        self,
        prompt: str,
        system_prompt: str = "Ты полезный технический ассистент.",
    ) -> AIResponse:
        """Отправляет запрос в внешний ИИ API или возвращает офлайн-ответ."""
        clean_prompt = prompt.strip()
        if not clean_prompt:
            raise ValueError("Промпт не может быть пустым")

        if not self.config.api_key and self._http_client is None:
            return AIResponse(
                answer=f"[Offline AI stub] Ответ на запрос: {clean_prompt}",
                model=self.config.model,
                provider="offline-fallback",
            )

        url = f"{self.config.base_url.rstrip('/')}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.config.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": clean_prompt},
            ],
            "temperature": 0.3,
        }

        try:
            if self._http_client is not None:
                response = self._http_client.post(
                    url, headers=headers, json=payload
                )
            else:
                with httpx.Client(timeout=self.config.timeout) as client:
                    response = client.post(
                        url, headers=headers, json=payload
                    )
            response.raise_for_status()
            data = response.json()
        except httpx.HTTPError as exc:
            raise RuntimeError(f"Ошибка обращения к ИИ API: {exc}") from exc

        try:
            content = data["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError, TypeError, AttributeError) as exc:
            raise RuntimeError("Некорректный формат ответа ИИ API") from exc

        return AIResponse(
            answer=content,
            model=str(data.get("model", self.config.model)),
            provider="external-http-api",
        )