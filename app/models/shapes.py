from PyQt6.QtCore import QPoint, QPointF, QRect
from PyQt6.QtGui import QPainter, QPainterPath, QPolygonF

from app.models.base import BaseShape


class RectangleShape(BaseShape):
    """Прямоугольник."""

    def contains_point(self, point: QPoint) -> bool:
        """Проверяет попадание точки в прямоугольник."""
        return self._rect.contains(point)

    def _draw_shape(self, painter: QPainter) -> None:
        """Рисует прямоугольник."""
        painter.drawRect(self._rect)


class SquareShape(RectangleShape):
    """Квадрат с равными сторонами."""

    def _build_resized_rect(self, dw: int, dh: int) -> QRect:
        """
        Изменяет размер квадрата, сохраняя равенство сторон.
        """
        delta = dw if abs(dw) >= abs(dh) else dh
        new_size = self._rect.width() + delta
        center = self._rect.center()

        next_rect = QRect(0, 0, new_size, new_size)
        next_rect.moveCenter(center)
        return next_rect


class EllipseShape(BaseShape):
    """Эллипс."""

    def contains_point(self, point: QPoint) -> bool:
        """Проверяет попадание точки в эллипс."""
        rx = self._rect.width() / 2
        ry = self._rect.height() / 2

        if rx <= 0 or ry <= 0:
            return False

        cx = self._rect.center().x()
        cy = self._rect.center().y()

        dx = point.x() - cx
        dy = point.y() - cy

        return (dx * dx) / (rx * rx) + (dy * dy) / (ry * ry) <= 1

    def _draw_shape(self, painter: QPainter) -> None:
        """Рисует эллипс."""
        painter.drawEllipse(self._rect)


class CircleShape(EllipseShape):
    """Круг как частный случай эллипса."""

    def _build_resized_rect(self, dw: int, dh: int) -> QRect:
        """
        Изменяет размер круга, сохраняя равенство сторон.
        """
        delta = dw if abs(dw) >= abs(dh) else dh
        new_size = self._rect.width() + delta
        center = self._rect.center()

        next_rect = QRect(0, 0, new_size, new_size)
        next_rect.moveCenter(center)
        return next_rect


class TriangleShape(BaseShape):
    """Равнобедренный треугольник внутри ограничивающего прямоугольника."""

    def contains_point(self, point: QPoint) -> bool:
        """Проверяет попадание точки в треугольник."""
        path = QPainterPath()
        polygon = self._polygon()
        path.addPolygon(polygon)
        return path.contains(QPointF(point))

    def _draw_shape(self, painter: QPainter) -> None:
        """Рисует треугольник."""
        painter.drawPolygon(self._polygon())

    def _polygon(self) -> QPolygonF:
        """
        Возвращает вершины треугольника.
        """
        top = QPointF(self._rect.center().x(), self._rect.top())
        left = QPointF(self._rect.left(), self._rect.bottom())
        right = QPointF(self._rect.right(), self._rect.bottom())
        return QPolygonF([top, left, right])
