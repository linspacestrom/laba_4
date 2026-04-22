from typing import List

from PyQt6.QtCore import QPoint, QRect
from PyQt6.QtGui import QColor

from app.models.base import BaseShape
from app.models.factory import ShapeFactory
from app.storage.shape import ShapeStorage


class EditorController:
    """Контроллер редактора."""

    def __init__(self, storage: ShapeStorage) -> None:
        """
        Инициализирует контроллер.

        Args:
            storage: Контейнер фигур.
        """
        self._storage = storage

    def add_shape(self, shape_type: str, point: QPoint, canvas_rect: QRect) -> BaseShape | None:
        """
        Создает и добавляет новую фигуру в контейнер.

        Args:
            shape_type: Тип создаваемой фигуры.
            point: Точка размещения фигуры.
            canvas_rect: Границы рабочей области.

        Returns:
            Созданная фигура или None, если фигура не поместилась.
        """
        shape = ShapeFactory.create(shape_type=shape_type, point=point)

        if not shape.ensure_inside(canvas_rect):
            return None

        self._storage.add(shape)
        self._storage.bring_to_front(shape)
        return shape

    def handle_click_selection(self, point: QPoint, ctrl_pressed: bool) -> list[BaseShape] | None:
        """
        Обрабатывает выделение фигур по клику.

        Args:
            point: Точка клика.
            ctrl_pressed: Нажат ли Ctrl.

        Returns:
            Верхняя фигура под курсором или None.
        """
        shapes = self._storage.get_shapes_at_point(point)

        if not shapes:
            if not ctrl_pressed:
                self._storage.clear_selection()
            return None

        for shape in shapes:
            if ctrl_pressed:
                if not shape.is_selected():
                    shape.toggle_selection()
            else:
                self._storage.clear_selection()
                shape.select()

            self._storage.bring_to_front(shape)
        return shapes

    def delete_selected(self) -> int:
        """
        Удаляет выделенные фигуры.

        Returns:
            Количество удаленных фигур.
        """
        return self._storage.remove_selected()

    def move_selected(self, dx: int, dy: int, canvas_rect: QRect) -> int:
        """
        Перемещает выделенные фигуры.

        Args:
            dx: Смещение по X.
            dy: Смещение по Y.
            canvas_rect: Границы рабочей области.

        Returns:
            Количество реально перемещенных фигур.
        """
        moved_count = 0

        for shape in self._storage.selected_shapes():
            if shape.move_by(dx=dx, dy=dy, canvas_rect=canvas_rect):
                moved_count += 1

        return moved_count

    def resize_selected(self, dw: int, dh: int, canvas_rect: QRect) -> int:
        """
        Изменяет размер выделенных фигур.

        Args:
            dw: Изменение ширины.
            dh: Изменение высоты.
            canvas_rect: Границы рабочей области.

        Returns:
            Количество реально измененных фигур.
        """
        resized_count = 0

        for shape in self._storage.selected_shapes():
            if shape.resize_by(dw=dw, dh=dh, canvas_rect=canvas_rect):
                resized_count += 1

        return resized_count

    def recolor_selected(self, color: QColor) -> int:
        """
        Меняет цвет выделенных фигур.

        Args:
            color: Новый цвет.

        Returns:
            Количество измененных фигур.
        """
        changed_count = 0

        for shape in self._storage.selected_shapes():
            shape.set_fill_color(color)
            changed_count += 1

        return changed_count

    @staticmethod
    def get_shape_title(shape_type: str) -> str:
        return ShapeFactory.get_title(shape_type=shape_type)
