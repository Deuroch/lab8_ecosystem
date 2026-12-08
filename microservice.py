"""Мини-микросервис на FastAPI, объединяющий модули проекта (Пов. 1)."""

from typing import Literal
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field
import uvicorn

from ai_client import ExternalAIClient
from calculator import Calculator
from mvc_app import NoteController


app = FastAPI(
    title="Lab 8 Ecosystem Microservice",
    version="1.0.0",
    description="Микросервис калькулятора, MVC-заметок и ИИ-ассистента",
)

_default_controller = NoteController()
_default_ai_client = ExternalAIClient()


def get_note_controller() -> NoteController:
    """Провайдер зависимости MVC-контроллера заметок."""
    return _default_controller


def get_ai_client() -> ExternalAIClient:
    """Провайдер зависимости клиента внешнего ИИ API."""
    return _default_ai_client


class CalcRequest(BaseModel):
    """Схема входного запроса на вычисление."""

    operation: Literal["add", "sub", "mul", "div", "pow"]
    a: float
    b: float


class CalcResponse(BaseModel):
    """Схема ответа калькулятора."""

    operation: str
    result: float


class NoteCreateRequest(BaseModel):
    """Схема создания заметки через микросервис."""

    title: str = Field(..., min_length=1, max_length=100)
    body: str = Field(default="", max_length=500)


class NoteOut(BaseModel):
    """Схема ответа с данными заметки."""

    note_id: int
    title: str
    body: str
    rendered: str


class AIAskRequest(BaseModel):
    """Схема запроса к внешнему ИИ API."""

    prompt: str = Field(..., min_length=1, max_length=1000)


class AIAskResponse(BaseModel):
    """Схема ответа от внешнего ИИ API."""

    answer: str
    model: str
    provider: str


@app.get("/health")
def health_check() -> dict[str, str]:
    """Проверка работоспособности микросервиса."""
    return {"status": "ok", "service": "lab8-ecosystem"}


@app.post("/api/v1/calculate", response_model=CalcResponse)
def calculate(payload: CalcRequest) -> CalcResponse:
    """Выполняет арифметическую операцию через модуль Calculator."""
    calc = Calculator()
    ops = {
        "add": calc.add,
        "sub": calc.subtract,
        "mul": calc.multiply,
        "div": calc.divide,
        "pow": calc.power,
    }
    try:
        res = ops[payload.operation](payload.a, payload.b)
    except ZeroDivisionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return CalcResponse(operation=payload.operation, result=res)


@app.get("/api/v1/notes", response_model=list[NoteOut])
def list_notes(
    controller: NoteController = Depends(get_note_controller),
) -> list[NoteOut]:
    """Возвращает все заметки через MVC-контроллер."""
    notes, _ = controller.show_notes()
    return [
        NoteOut(
            note_id=n.note_id,
            title=n.title,
            body=n.body,
            rendered=controller.view.render_note(n),
        )
        for n in notes
    ]


@app.post("/api/v1/notes", response_model=NoteOut, status_code=201)
def create_note(
    payload: NoteCreateRequest,
    controller: NoteController = Depends(get_note_controller),
) -> NoteOut:
    """Создаёт новую заметку через MVC-контроллер."""
    try:
        note, rendered = controller.add_note(
            title=payload.title,
            body=payload.body,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return NoteOut(
        note_id=note.note_id,
        title=note.title,
        body=note.body,
        rendered=rendered,
    )


@app.post("/api/v1/ai/ask", response_model=AIAskResponse)
def ask_ai(
    payload: AIAskRequest,
    ai_client: ExternalAIClient = Depends(get_ai_client),
) -> AIAskResponse:
    """Проксирует запрос к внешнему ИИ API."""
    try:
        ai_res = ai_client.ask(payload.prompt)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return AIAskResponse(
        answer=ai_res.answer,
        model=ai_res.model,
        provider=ai_res.provider,
    )


if __name__ == "__main__":
    uvicorn.run("microservice:app", host="127.0.0.1", port=8000, reload=True)