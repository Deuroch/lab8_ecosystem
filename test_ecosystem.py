"""Интеграционные и модульные тесты всех компонентов ЛР №8."""

from fastapi.testclient import TestClient
import httpx
import pytest

from ai_client import AIConfig, ExternalAIClient
from cli_tool import run_cli
from microservice import app, get_ai_client, get_note_controller
from mvc_app import NoteController
from test_calculator import (
    test_basic_arithmetic,
    test_calculation_history,
    test_division_by_zero,
)


def test_cli_argparse(capsys: pytest.CaptureFixture[str]) -> None:
    """Проверяет работу CLI argparse на валидных и ошибочных входах."""
    code_ok = run_cli(["div", "10", "4", "--precision", "3"])
    captured_ok = capsys.readouterr()
    assert code_ok == 0
    assert "2.500" in captured_ok.out

    code_err = run_cli(["div", "5", "0"])
    captured_err = capsys.readouterr()
    assert code_err == 1
    assert "Деление на ноль" in captured_err.err


def test_mvc_architecture() -> None:
    """Проверяет разделение Model, View и Controller."""
    controller = NoteController()
    _, empty_view = controller.show_notes()
    assert empty_view == "Список заметок пуст."

    note, rendered = controller.add_note("ЛР 8", "Проверить MVC")
    assert note.note_id == 1
    assert rendered == "[1] ЛР 8: Проверить MVC"

    deleted, status_text = controller.remove_note(1)
    assert deleted is True
    assert status_text == "Статус: Заметка удалена"


def test_external_ai_api_client() -> None:
    """Проверяет HTTP-интеграцию с внешним ИИ API и офлайн-режим."""

    def mock_handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer test-secret-key"
        assert request.url.path == "/v1/chat/completions"
        return httpx.Response(
            status_code=200,
            json={
                "model": "gpt-4o-mini",
                "choices": [
                    {"message": {"content": "Ответ от внешнего ИИ API"}}
                ],
            },
        )

    transport = httpx.MockTransport(mock_handler)
    mock_http = httpx.Client(transport=transport)
    config = AIConfig(api_key="test-secret-key")
    client = ExternalAIClient(config=config, http_client=mock_http)

    result = client.ask("Объясни паттерн MVC")
    assert result.answer == "Ответ от внешнего ИИ API"
    assert result.provider == "external-http-api"

    # Проверка офлайн-фоллбэка без API-ключа
    offline_client = ExternalAIClient(config=AIConfig(api_key=""))
    offline_res = offline_client.ask("Тест")
    assert offline_res.provider == "offline-fallback"


def test_fastapi_microservice() -> None:
    """Проверяет эндпоинты мини-микросервиса FastAPI."""
    isolated_controller = NoteController()
    isolated_ai = ExternalAIClient(config=AIConfig(api_key=""))

    app.dependency_overrides[get_note_controller] = (
        lambda: isolated_controller
    )
    app.dependency_overrides[get_ai_client] = lambda: isolated_ai

    try:
        client = TestClient(app)

        health = client.get("/health")
        assert health.status_code == 200
        assert health.json()["status"] == "ok"

        calc_ok = client.post(
            "/api/v1/calculate",
            json={"operation": "mul", "a": 6, "b": 7},
        )
        assert calc_ok.status_code == 200
        assert calc_ok.json()["result"] == 42

        calc_zero = client.post(
            "/api/v1/calculate",
            json={"operation": "div", "a": 6, "b": 0},
        )
        assert calc_zero.status_code == 400

        note_resp = client.post(
            "/api/v1/notes",
            json={"title": "Микросервис", "body": "Работает"},
        )
        assert note_resp.status_code == 201
        assert note_resp.json()["rendered"] == "[1] Микросервис: Работает"

        ai_resp = client.post(
            "/api/v1/ai/ask",
            json={"prompt": "Привет, ИИ!"},
        )
        assert ai_resp.status_code == 200
        assert "Привет, ИИ!" in ai_resp.json()["answer"]
    finally:
        app.dependency_overrides.clear()


if __name__ == "__main__":
    test_basic_arithmetic()
    test_division_by_zero()
    test_calculation_history()
    assert run_cli(["add", "7", "8"]) == 0
    assert run_cli(["div", "7", "0"]) == 1
    test_mvc_architecture()
    test_external_ai_api_client()
    test_fastapi_microservice()
    print("Все тесты лабораторной №8 успешно пройдены!")