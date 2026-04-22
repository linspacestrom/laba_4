from abc import ABC, abstractmethod

from PyQt6.QtCore import QPoint, QRect, Qt
from PyQt6.QtGui import QBrush, QColor, QPainter, QPen

from app.constants import (
    DEFAULT_BORDER_COLOR,
    DEFAULT_BORDER_WIDTH,
    DEFAULT_FILL_COLOR,
    MIN_SHAPE_SIZE,
    SELECTED_BORDER_COLOR,
    SELECTED_BORDER_WIDTH,
)


class BaseShape(ABC):
    """Базовый класс фигуры с общей логикой выделения, перемещения и размера."""

    def __init__(
        self,
        rect: QRect,
        fill_color: QColor = DEFAULT_FILL_COLOR,
        border_color: QColor = DEFAULT_BORDER_COLOR,
    ) -> None:
        """
        Инициализирует фигуру.

        Args:
            rect: Ограничивающий прямоугольник фигуры.
            fill_color: Цвет заливки.
            border_color: Цвет контура.
        """
        self._rect = QRect(rect)
        self._fill_color = QColor(fill_color)
        self._border_color = QColor(border_color)
        self._is_selected = False

    def rect(self) -> QRect:
        """Возвращает ограничивающий прямоугольник фигуры."""
        return QRect(self._rect)

    def is_selected(self) -> bool:
        """Возвращает признак выделения."""
        return self._is_selected

    def select(self) -> None:
        """Выделяет фигуру."""
        self._is_selected = True

    def deselect(self) -> None:
        """Снимает выделение."""
        self._is_selected = False

    def toggle_selection(self) -> None:
        """Переключает выделение фигуры."""
        self._is_selected = not self._is_selected

    def set_fill_color(self, color: QColor) -> None:
        """
        Изменяет цвет заливки.

        Args:
            color: Новый цвет.
        """
        self._fill_color = QColor(color)

    def move_by(self, dx: int, dy: int, canvas_rect: QRect) -> bool:
        """
        Перемещает фигуру на заданное смещение.

        Args:
            dx: Смещение по X.
            dy: Смещение по Y.
            canvas_rect: Границы рабочей области.

        Returns:
            True, если перемещение выполнено.
        """
        next_rect = QRect(self._rect)
        next_rect.translate(dx, dy)

        if not self._fits_inside(next_rect, canvas_rect):
            return False

        self._rect = next_rect
        return True

    def resize_by(self, dw: int, dh: int, canvas_rect: QRect) -> bool:
        """
        Изменяет размер фигуры.

        Args:
            dw: Изменение ширины.
            dh: Изменение высоты.
            canvas_rect: Границы рабочей области.

        Returns:
            True, если размер успешно изменен.
        """
        next_rect = self._build_resized_rect(dw=dw, dh=dh)

        if not self._is_valid_size(next_rect):
            return False

        if not self._fits_inside(next_rect, canvas_rect):
            return False

        self._rect = next_rect
        return True

    def ensure_inside(self, canvas_rect: QRect) -> bool:
        """
        Сдвигает фигуру внутрь рабочей области при необходимости.

        Args:
            canvas_rect: Границы рабочей области.

        Returns:
            True, если фигура может находиться внутри области.
        """
        next_rect = QRect(self._rect)

        if next_rect.width() > canvas_rect.width() or next_rect.height() > canvas_rect.height():
            return False

        if next_rect.left() < canvas_rect.left():
            next_rect.moveLeft(canvas_rect.left())

        if next_rect.top() < canvas_rect.top():
            next_rect.moveTop(canvas_rect.top())

        if next_rect.right() > canvas_rect.right():
            next_rect.moveRight(canvas_rect.right())

        if next_rect.bottom() > canvas_rect.bottom():
            next_rect.moveBottom(canvas_rect.bottom())

        self._rect = next_rect
        return True

    def draw(self, painter: QPainter) -> None:
        """
        Рисует фигуру и при необходимости рамку выделения.

        Args:
            painter: Объект рисования.
        """
        pen = QPen(self._border_color, DEFAULT_BORDER_WIDTH)
        brush = QBrush(self._fill_color)

        painter.setPen(pen)
        painter.setBrush(brush)

        self._draw_shape(painter)

        if self._is_selected:
            self._draw_selection(painter)

    def center(self) -> QPoint:
        """Возвращает центр ограничивающего прямоугольника."""
        return self._rect.center()

    def _draw_selection(self, painter: QPainter) -> None:
        """
        Рисует рамку выделения вокруг фигуры.

        Args:
            painter: Объект рисования.
        """
        selection_pen = QPen(SELECTED_BORDER_COLOR, SELECTED_BORDER_WIDTH, Qt.PenStyle.DashLine)
        painter.setPen(selection_pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(self._rect.adjusted(-3, -3, 3, 3))

    def _fits_inside(self, rect: QRect, canvas_rect: QRect) -> bool:
        """
        Проверяет, помещается ли прямоугольник фигуры в рабочую область.

        Args:
            rect: Проверяемый прямоугольник.
            canvas_rect: Границы рабочей области.

        Returns:
            True, если полностью помещается.
        """
        return (
            rect.left() >= canvas_rect.left()
            and rect.top() >= canvas_rect.top()
            and rect.right() <= canvas_rect.right()
            and rect.bottom() <= canvas_rect.bottom()
        )

    def _is_valid_size(self, rect: QRect) -> bool:
        """
        Проверяет минимально допустимый размер фигуры.

        Args:
            rect: Проверяемый прямоугольник.

        Returns:
            True, если размер допустим.
        """
        return rect.width() >= MIN_SHAPE_SIZE and rect.height() >= MIN_SHAPE_SIZE

    def _build_resized_rect(self, dw: int, dh: int) -> QRect:
        """
        Строит новый прямоугольник после изменения размера.

        Размер меняется относительно центра.

        Args:
            dw: Изменение ширины.
            dh: Изменение высоты.

        Returns:
            Новый прямоугольник.
        """
        new_width = self._rect.width() + dw
        new_height = self._rect.height() + dh
        center = self._rect.center()

        next_rect = QRect(0, 0, new_width, new_height)
        next_rect.moveCenter(center)
        return next_rect

    @abstractmethod
    def contains_point(self, point: QPoint) -> bool:
        """
        Проверяет попадание точки в фигуру.

        Args:
            point: Проверяемая точка.

        Returns:
            True, если точка внутри фигуры.
        """

    @abstractmethod
    def _draw_shape(self, painter: QPainter) -> None:
        """
        Рисует конкретную фигуру.

        Args:
            painter: Объект рисования.
        """
