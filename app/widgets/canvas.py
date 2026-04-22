from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor, QKeyEvent, QMouseEvent, QPainter
from PyQt6.QtWidgets import QColorDialog, QWidget

from app.constants import (
    CANVAS_BACKGROUND_COLOR,
    MOVE_STEP,
    RESIZE_STEP,
)
from app.controllers.editor import EditorController
from app.models.factory import ShapeFactory
from app.storage.shape import ShapeStorage


class CanvasWidget(QWidget):
    """Холст для рисования, выделения и редактирования фигур."""

    status_message_changed = pyqtSignal(str)

    def __init__(
        self,
        storage: ShapeStorage,
        controller: EditorController,
        parent: QWidget | None = None,
    ) -> None:
        """
        Инициализирует холст.

        Args:
            storage: Контейнер фигур.
            controller: Контроллер редактора.
            parent: Родительский виджет.
        """
        super().__init__(parent)
        self._storage = storage
        self._controller = controller
        self._current_tool = ShapeFactory.RECTANGLE

        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setAutoFillBackground(True)

        palette = self.palette()
        palette.setColor(self.backgroundRole(), CANVAS_BACKGROUND_COLOR)
        self.setPalette(palette)

        self._update_status()

    def set_current_tool(self, shape_type: str) -> None:
        """
        Устанавливает текущий инструмент создания фигур.

        Args:
            shape_type: Тип фигуры.
        """
        self._current_tool = shape_type

    def tool_label(self) -> str:
        """
        Возвращает человекочитаемое имя текущего инструмента.
        """
        return self._controller.get_shape_title(self._current_tool)

    def paintEvent(self, event) -> None:  # type: ignore[override]
        """
        Перерисовывает все фигуры на холсте.
        """
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        for shape in self._storage:
            shape.draw(painter)

        super().paintEvent(event)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        """
        Обрабатывает клик мыши.

        Логика:
        - ЛКМ по фигуре: выделение
        - Ctrl + ЛКМ по фигуре: множественное выделение
        - ЛКМ по пустому месту: создание новой фигуры текущего типа
        """
        self.setFocus()

        if event.button() != Qt.MouseButton.LeftButton:
            super().mousePressEvent(event)
            return

        click_point = event.position().toPoint()
        ctrl_pressed = bool(event.modifiers() & Qt.KeyboardModifier.ControlModifier)

        selected_shapes = self._controller.handle_click_selection(
            point=click_point,
            ctrl_pressed=ctrl_pressed,
        )

        if selected_shapes is None:
            created_shape = self._controller.add_shape(
                shape_type=self._current_tool,
                point=click_point,
                canvas_rect=self.rect(),
            )

            if created_shape is None:
                self._update_status("Фигура не помещается в рабочую область")
            else:
                self._storage.clear_selection()
                created_shape.select()
                self._update_status(f"Создан объект: {self.tool_label()}")
        else:
            self._update_status("Изменено выделение")

        self.update()
        super().mousePressEvent(event)

    def keyPressEvent(self, event: QKeyEvent) -> None:
        """
        Обрабатывает управление с клавиатуры.

        Поддерживаются:
        - Delete: удалить
        - Стрелки: перемещение
        - Shift + стрелки: изменение размера
        - Ctrl + Shift + C: выбор цвета
        """
        key = event.key()
        modifiers = event.modifiers()
        shift_pressed = bool(modifiers & Qt.KeyboardModifier.ShiftModifier)
        ctrl_pressed = bool(modifiers & Qt.KeyboardModifier.ControlModifier)

        if key == Qt.Key.Key_Delete:
            deleted_count = self._controller.delete_selected()
            self._update_status(f"Удалено объектов: {deleted_count}")
            self.update()
            event.accept()
            return

        if ctrl_pressed and shift_pressed and key == Qt.Key.Key_C:
            self._change_selected_color()
            event.accept()
            return

        if key in (
            Qt.Key.Key_Left,
            Qt.Key.Key_Right,
            Qt.Key.Key_Up,
            Qt.Key.Key_Down,
        ):
            if shift_pressed:
                self._handle_resize_key(key)
            else:
                self._handle_move_key(key)

            self.update()
            event.accept()
            return

        super().keyPressEvent(event)

    def _handle_move_key(self, key: int) -> None:
        """
        Обрабатывает перемещение выделенных фигур стрелками.

        Args:
            key: Код клавиши.
        """
        dx = 0
        dy = 0

        if key == Qt.Key.Key_Left:
            dx = -MOVE_STEP
        elif key == Qt.Key.Key_Right:
            dx = MOVE_STEP
        elif key == Qt.Key.Key_Up:
            dy = -MOVE_STEP
        elif key == Qt.Key.Key_Down:
            dy = MOVE_STEP

        moved_count = self._controller.move_selected(dx=dx, dy=dy, canvas_rect=self.rect())
        self._update_status(f"Перемещено объектов: {moved_count}")

    def _handle_resize_key(self, key: int) -> None:
        """
        Обрабатывает изменение размера выделенных фигур.

        Args:
            key: Код клавиши.
        """
        dw = 0
        dh = 0

        if key == Qt.Key.Key_Left:
            dw = -RESIZE_STEP
        elif key == Qt.Key.Key_Right:
            dw = RESIZE_STEP
        elif key == Qt.Key.Key_Up:
            dh = -RESIZE_STEP
        elif key == Qt.Key.Key_Down:
            dh = RESIZE_STEP

        resized_count = self._controller.resize_selected(
            dw=dw,
            dh=dh,
            canvas_rect=self.rect(),
        )
        self._update_status(f"Изменен размер объектов: {resized_count}")

    def _change_selected_color(self) -> None:
        """Открывает стандартный диалог выбора цвета для выделенных фигур."""
        color = QColorDialog.getColor(
            initial=QColor(100, 181, 246),
            parent=self,
            title="Выберите цвет фигуры",
        )

        if not color.isValid():
            self._update_status("Выбор цвета отменен")
            return

        changed_count = self._controller.recolor_selected(color=color)
        self._update_status(f"Изменен цвет объектов: {changed_count}")

    def _update_status(self, extra_message: str | None = None) -> None:
        """
        Обновляет сообщение в статус-баре.

        Args:
            extra_message: Дополнительное сообщение.
        """
        total_count = len(self._storage)
        selected_count = len(self._storage.selected_shapes())

        message = (
            f"Инструмент: {self.tool_label()} | "
            f"Всего объектов: {total_count} | "
            f"Выделено: {selected_count}"
        )

        if extra_message:
            message = f"{message} | {extra_message}"

        self.status_message_changed.emit(message)
