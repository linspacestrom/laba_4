from PyQt6.QtCore import QPoint, QRect

from app.constants import (
    DEFAULT_SHAPE_HEIGHT,
    DEFAULT_SHAPE_WIDTH,
)
from app.models.base import BaseShape
from app.models.shapes import (
    CircleShape,
    EllipseShape,
    RectangleShape,
    SquareShape,
    TriangleShape,
)


class ShapeFactory:
    """Фабрика для создания фигур по строковому типу."""

    RECTANGLE = "rectangle"
    SQUARE = "square"
    ELLIPSE = "ellipse"
    CIRCLE = "circle"
    TRIANGLE = "triangle"
    LINE = "line"

    SHAPE_TITLES = {
        RECTANGLE: "Прямоугольник",
        SQUARE: "Квадрат",
        ELLIPSE: "Эллипс",
        CIRCLE: "Круг",
        TRIANGLE: "Треугольник",
    }

    @classmethod
    def create(cls, shape_type: str, point: QPoint) -> BaseShape:
        """
        Создает фигуру заданного типа.

        Args:
            shape_type: Тип фигуры.
            point: Точка создания фигуры.

        Returns:
            Экземпляр фигуры.

        Raises:
            ValueError: Если тип фигуры неизвестен.
        """
        if shape_type == cls.RECTANGLE:
            return RectangleShape(
                QRect(point.x(), point.y(), DEFAULT_SHAPE_WIDTH, DEFAULT_SHAPE_HEIGHT)
            )

        if shape_type == cls.SQUARE:
            return SquareShape(
                QRect(point.x(), point.y(), DEFAULT_SHAPE_WIDTH, DEFAULT_SHAPE_WIDTH)
            )

        if shape_type == cls.ELLIPSE:
            return EllipseShape(
                QRect(point.x(), point.y(), DEFAULT_SHAPE_WIDTH, DEFAULT_SHAPE_HEIGHT)
            )

        if shape_type == cls.CIRCLE:
            return CircleShape(
                QRect(point.x(), point.y(), DEFAULT_SHAPE_WIDTH, DEFAULT_SHAPE_WIDTH)
            )

        if shape_type == cls.TRIANGLE:
            return TriangleShape(
                QRect(point.x(), point.y(), DEFAULT_SHAPE_WIDTH, DEFAULT_SHAPE_HEIGHT)
            )

        raise ValueError(f"Неизвестный тип фигуры: {shape_type}")

    @classmethod
    def get_title(cls, shape_type: str) -> str:
        return cls.SHAPE_TITLES[shape_type]
