from collections.abc import Iterator

from PyQt6.QtCore import QPoint

from app.models.base import BaseShape


class ShapeStorage:
    """Контейнер для хранения и поиска фигур."""

    def __init__(self) -> None:
        """Создает пустой контейнер."""
        self._items: list[BaseShape] = []

    def add(self, shape: BaseShape) -> None:
        """
        Добавляет фигуру в контейнер.

        Args:
            shape: Добавляемая фигура.
        """
        self._items.append(shape)

    def __iter__(self) -> Iterator[BaseShape]:
        """Позволяет перебирать фигуры циклом."""
        return iter(self._items)

    def __len__(self) -> int:
        """Возвращает количество фигур."""
        return len(self._items)

    def clear_selection(self) -> None:
        """Снимает выделение со всех фигур."""
        for shape in self._items:
            shape.deselect()

    def selected_shapes(self) -> list[BaseShape]:
        """
        Возвращает список выделенных фигур.
        """
        return [shape for shape in self._items if shape.is_selected()]

    def remove_selected(self) -> int:
        """
        Удаляет все выделенные фигуры.

        Returns:
            Количество удаленных фигур.
        """
        before_count = len(self._items)
        self._items = [shape for shape in self._items if not shape.is_selected()]
        return before_count - len(self._items)

    def get_shapes_at_point(self, point: QPoint) -> list[BaseShape]:
        """
        Возвращает фигуры под курсором.

        Поиск идет с конца, чтобы первая фигура была верхней.

        Args:
            point: Проверяемая точка.

        Returns:
            Список фигур под точкой.
        """
        result: list[BaseShape] = []

        for shape in reversed(self._items):
            if shape.contains_point(point):
                result.append(shape)

        return result

    def bring_to_front(self, target: BaseShape) -> None:
        """
        Поднимает фигуру наверх

        Args:
            target: Фигура, которую нужно поднять.
        """
        if target not in self._items:
            return

        self._items.remove(target)
        self._items.append(target)
