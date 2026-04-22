from collections.abc import Callable

from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import QMainWindow, QStatusBar, QToolBar

from app.constants import STATUS_READY, WINDOW_HEIGHT, WINDOW_MIN_SIZE, WINDOW_TITLE, WINDOW_WIDTH
from app.controllers.editor import EditorController
from app.models.factory import ShapeFactory
from app.storage.shape import ShapeStorage
from app.widgets.canvas import CanvasWidget


class MainWindow(QMainWindow):
    """Главное окно редактора фигур."""

    def __init__(self, storage: ShapeStorage) -> None:
        """
        Создает главное окно.

        Args:
            storage: Контейнер фигур.
            controller: Контроллер редактора.
        """
        super().__init__()
        self._storage = storage
        self._controller = EditorController(storage)

        self.setWindowTitle(WINDOW_TITLE)
        self.resize(WINDOW_WIDTH, WINDOW_HEIGHT)
        self.setMinimumSize(WINDOW_MIN_SIZE)

        self._status_bar = QStatusBar(self)
        self.setStatusBar(self._status_bar)

        self._canvas = CanvasWidget(storage=self._storage, controller=self._controller, parent=self)
        self._canvas.status_message_changed.connect(self._show_status_message)
        self.setCentralWidget(self._canvas)

        self._build_menu()
        self._build_toolbar()

        self._show_status_message(STATUS_READY)

    def _build_menu(self) -> None:
        """Создает меню приложения."""
        menu_bar = self.menuBar()
        shapes_menu = menu_bar.addMenu("Фигуры")
        self._register_shape_actions(shapes_menu)

    def _build_toolbar(self) -> None:
        """Создает панель инструментов."""
        toolbar = QToolBar("Инструменты", self)
        self.addToolBar(toolbar)
        self._register_shape_actions(toolbar)

    def _add_shape_action(
        self,
        parent: QToolBar | object,
        title: str,
        shape_type: str,
    ) -> None:
        """
        Добавляет действие выбора инструмента.

        Args:
            parent: Меню или toolbar.
            title: Отображаемое название.
            shape_type: Тип фигуры.
        """
        action = QAction(title, self)
        action.triggered.connect(self._build_tool_callback(shape_type=shape_type))
        parent.addAction(action)

    def _build_tool_callback(self, shape_type: str) -> Callable[[], None]:
        """
        Создает callback выбора инструмента.

        Args:
            shape_type: Тип фигуры.

        Returns:
            Функция обратного вызова.
        """

        def callback() -> None:
            self._canvas.set_current_tool(shape_type)
            self._show_status_message(f"Выбран инструмент: {self._canvas.tool_label()}")

        return callback

    def _show_status_message(self, message: str) -> None:
        """
        Показывает сообщение в статус-баре.

        Args:
            message: Текст сообщения.
        """
        self._status_bar.showMessage(message)

    def _register_shape_actions(self, parent: QToolBar | object) -> None:
        self._add_shape_action(
            parent=parent,
            title="Прямоугольник",
            shape_type=ShapeFactory.RECTANGLE,
        )
        self._add_shape_action(
            parent=parent,
            title="Квадрат",
            shape_type=ShapeFactory.SQUARE,
        )
        self._add_shape_action(
            parent=parent,
            title="Эллипс",
            shape_type=ShapeFactory.ELLIPSE,
        )
        self._add_shape_action(
            parent=parent,
            title="Круг",
            shape_type=ShapeFactory.CIRCLE,
        )
        self._add_shape_action(
            parent=parent,
            title="Треугольник",
            shape_type=ShapeFactory.TRIANGLE,
        )
