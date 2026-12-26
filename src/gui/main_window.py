from pathlib import Path

from PyQt6.QtCore import Qt, QEvent, QTimer, QThread, pyqtSignal, QPoint
from PyQt6.QtGui import QCloseEvent
from PyQt6.QtWidgets import (
    QFileDialog,
    QMainWindow,
    QMessageBox,
    QMenu)

from utils.output_rich import Rich
from gui.ui.ui_main_window import Ui_MainWindow


class MainWindow(QMainWindow):

    flag_show_butter_menu: bool|None = None
    def __init__(self):
        super().__init__()

        self.flag_show_butter_menu = False

        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        # перетаскивание окна
        self.ui.main_back_widget.installEventFilter(self)

        self.connection_signal()
        self.set_visible_tabs()

        # подключение стиля из qss
        base = Path(__file__).resolve().parent
        qss_path = base / "styles/standard-theme-style.qss"

        if qss_path.exists():
            with open(qss_path, "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())
        else:
            Rich.warning_log(f"QSS-файл не найден: {qss_path}")

        self.set_styles_for_buttons()

        self.base_position_gradient: float = 0.0
        self.direction_animation: int = 1
        self.speed: float = 0.02

        self.gradient_1_pos: float = 0.4
        self.gradient_2_pos: float = 0.7
        self.opacity_animation: float = 0.025

        self.change_color: int = 1
        self.change_color_direction: int = 1

        self.gradient_timer = QTimer(self)
        self.gradient_timer.timeout.connect(self.update_animation_gradient)
        self.gradient_timer.start(40)

    def eventFilter(self, obj, event) -> bool:
        """
        Функция для перемещения окна перетаскиванием за сожержимое
        """
        if (obj is self.ui.main_back_widget
                and event.type() == QEvent.Type.MouseButtonPress
                and event.button() == Qt.MouseButton.LeftButton):
            self.windowHandle().startSystemMove()
        return super().eventFilter(obj, event)

    def closeEvent(self, event: QCloseEvent) -> None:
        """
        Ловит событие закрытия окна и выводит лог о закрытии окна.

        :param event: событие закрытия окна
        """
        Rich.exit_log("Выход из приложения - закрытие главного окна")

        if hasattr(self, "gradient_timer"):
            self.gradient_timer.stop()
            Rich.debug_log("Таймер для гралиента остановлен")

    def update_animation_gradient(self) -> None:
        """
        Анимация градиента: плавное смещение блика по виджету туда-обратно
        и периодическое изменение яркости его цвета.

        :return: None
        """

        r, g, b = 124, 252, 0

        # Смещение позиции градиента: движение и разворот на границах
        self.base_position_gradient += self.speed * self.direction_animation

        if self.base_position_gradient >= 0.7:
            self.base_position_gradient = 0.7
            self.direction_animation = -1

        elif self.base_position_gradient <= 0.0:
            self.base_position_gradient = 0.0
            self.direction_animation = 1

        pos = self.base_position_gradient

        self.change_color += 0.5 * self.change_color_direction

        if self.change_color >= 40:
            self.change_color = 40
            self.change_color_direction = -1
        elif self.change_color <= 1:
            self.change_color = 1
            self.change_color_direction = 1

        index_changed_color = int(self.change_color * 0.5)

        change_red = min(255, r + index_changed_color)
        change_green = min(255, g + index_changed_color)
        change_blue = min(255, b + index_changed_color)

        self.ui.main_back_widget.setStyleSheet(f"""
            QWidget#main_back_widget {{
                background: qlineargradient(
                    x1: 0.75, y1: 1, x2: 0.25, y2: 0.2,
                    stop: 0 rgba({r}, {g}, {b}, 0.0),
                    stop: {self.gradient_1_pos + pos * 0.3} rgba({r}, {g}, {b},
                    {self.opacity_animation:.2f}),
                    stop: {self.gradient_2_pos + pos * 0.3} rgba({change_red * 0.5:.0f},
                    {change_green * 0.5:.0f}, {change_blue * 0.5:.0f},
                    {self.opacity_animation:.2f}),
                    stop: 1 rgba({change_red}, {change_green}, {change_blue},
                    {self.opacity_animation * 4:.2f})
                );
                border-radius: 10px;
            }}
        """)

    def set_styles_for_buttons(self):
        """
        Функция для установки стилей и изображения на фон
        для кнопок запуска и остановки процесса
        """
        butter_button_path = Path("resources/images/icons/butter-button.png")

        self.ui.butter_button.setStyleSheet(f"""
                QPushButton {{
                   background-image: url({butter_button_path.as_posix()});
                   background-repeat: no-repeat;
                   background-position: center;
                   border: none;
                   background-color: transparent;
                   border-radius: 5px;
               }}
               QPushButton:hover {{
                   background-color: rgba(255, 255, 255, 0.08);
               }}
               QPushButton:pressed {{
                   background-color: rgba(255, 255, 255, 0.15);
               }}
           """)
        self.ui.butter_button.setText("=")

    def set_visible_tabs(self) -> None:
        """
        Метод для скрытия вкладок виджета с вкладками, чтобы их можно можно было
        открывать только кнопками

        :return: None
        """
        self.ui.tab_widget_main.setTabVisible(3, False)
        self.ui.tab_widget_main.setTabVisible(4, False)

    def connection_signal(self) -> None:
        """
        Метод для подключения сигналов для кнопок интерфейса

        :return: None
        """
        # бутерброд меню
        self.ui.widget_for_menu.setVisible(False)
        self.ui.butter_button.clicked.connect(self.open_butter_menu)

        # кнопки интерфейса
        self.ui.open_general.clicked.connect(self.open_general_tab)
        self.ui.user_profile_img.clicked.connect(self.open_user_profile_tab)
        self.ui.open_user_profile.clicked.connect(self.open_user_profile_tab)
        self.ui.open_settings.clicked.connect(self.open_settings_tab)
        self.ui.button_general_settings.clicked.connect(self.settings_open_general)
        self.ui.button_interface_settings.clicked.connect(self.settings_open_interface)
        self.ui.button_for_loading_window_settings.clicked.connect(self.settings_open_loading_window)

    def open_settings_tab(self) -> None:
        """
        Метод для открытия вкладки настроек приложения

        :return:None
        """
        self.ui.tab_widget_main.setCurrentIndex(3)
        Rich.debug_log("Открыта вкладка настроек приложения")

    def open_user_profile_tab(self) -> None:
        """
        Метод для открытия вкладки профиля пользователя

        :return:None
        """
        self.ui.tab_widget_main.setCurrentIndex(4)
        Rich.debug_log("Открыта вкладка профиля пользователя")

    def open_general_tab(self) -> None:
        """
        Метод для открытия главной вкладки профиля

        :return: None
        """
        self.ui.tab_widget_main.setCurrentIndex(0)
        Rich.debug_log("Открыта главная вкладка")

    def open_butter_menu(self) -> None:
        """
        Метод для открытия меню-"бутерброда".
        Открывает меню с основными кнопками интерфейса в правой области окна

        :return: None
        """
        if self.flag_show_butter_menu == False:
            self.ui.widget_for_menu.setVisible(True)
            self.flag_show_butter_menu = True
        else:
            self.ui.widget_for_menu.setVisible(False)
            self.flag_show_butter_menu = False

    def settings_open_general(self) -> None:
        """
        Метод для переключения страницы на вкладке настроек на страницу с
        основными настроками приложения

        :return: None
        """
        self.ui.stackedWidget_settings.setCurrentIndex(0)
        Rich.debug_log("Открыта страница основных настроек из вкладки настроек")

    def settings_open_interface(self) -> None:
        """
        Метод для переключения страницы на вкладке настроек на страницу с
        настроками интерфейса приложения

        :return: None
        """
        self.ui.stackedWidget_settings.setCurrentIndex(1)
        Rich.debug_log("Открыта страница настроек интерфейса из вкладки настроек")

    def settings_open_loading_window(self) -> None:
        """
        Метод для переключения страницы на вкладке настроек на страницу с
        настроками загрузочного окна приложения

        :return: None
        """
        self.ui.stackedWidget_settings.setCurrentIndex(2)
        Rich.debug_log("Открыта страница настроек загрузочного окна из вкладки настроек")
