"""Реализация приложения заметок по архитектурному шаблону MVC (Ср. 10)."""

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class NoteItem:
    """Сущность заметки в слое Model."""

    note_id: int
    title: str
    body: str


class NoteModel:
    """Model: хранение данных заметок и бизнес-валидация."""

    def __init__(self) -> None:
        self._notes: dict[int, NoteItem] = {}
        self._next_id: int = 1

    def create(self, title: str, body: str) -> NoteItem:
        """Создаёт и сохраняет новую заметку после проверки заголовка."""
        clean_title = title.strip()
        if not clean_title:
            raise ValueError("Заголовок заметки не может быть пустым")
        note = NoteItem(
            note_id=self._next_id,
            title=clean_title,
            body=body.strip(),
        )
        self._notes[self._next_id] = note
        self._next_id += 1
        return note

    def get_all(self) -> list[NoteItem]:
        """Возвращает список всех заметок по возрастанию ID."""
        return list(self._notes.values())

    def delete(self, note_id: int) -> bool:
        """Удаляет заметку по ID. Возвращает True при успехе."""
        return self._notes.pop(note_id, None) is not None


class NoteView:
    """View: форматирование данных модели для отображения пользователю."""

    @staticmethod
    def render_note(note: NoteItem) -> str:
        """Форматирует одну заметку в читаемую строку."""
        return f"[{note.note_id}] {note.title}: {note.body}"

    @classmethod
    def render_list(cls, notes: list[NoteItem]) -> str:
        """Форматирует список заметок."""
        if not notes:
            return "Список заметок пуст."
        return "\n".join(cls.render_note(item) for item in notes)

    @staticmethod
    def render_status(message: str) -> str:
        """Форматирует служебное уведомление."""
        return f"Статус: {message}"


class NoteController:
    """Controller: связывает пользовательские запросы с Model и View."""

    def __init__(
        self,
        model: Optional[NoteModel] = None,
        view: Optional[NoteView] = None,
    ) -> None:
        self.model = model if model is not None else NoteModel()
        self.view = view if view is not None else NoteView()

    def add_note(self, title: str, body: str) -> tuple[NoteItem, str]:
        """Обрабатывает создание заметки и возвращает объект и текст View."""
        note = self.model.create(title=title, body=body)
        rendered = self.view.render_note(note)
        return note, rendered

    def show_notes(self) -> tuple[list[NoteItem], str]:
        """Возвращает список моделей и отформатированное представление."""
        notes = self.model.get_all()
        return notes, self.view.render_list(notes)

    def remove_note(self, note_id: int) -> tuple[bool, str]:
        """Обрабатывает удаление заметки и возвращает статус для View."""
        deleted = self.model.delete(note_id)
        msg = "Заметка удалена" if deleted else "Заметка не найдена"
        return deleted, self.view.render_status(msg)