import sys

from PyQt6.QtWidgets import QApplication

from core.settings_manager import Settings
from utils.output_rich import Rich
from gui.loading_window import MyLoadingWindow
from gui.main_window import MainWindow


def start_with_loading_window() -> None:
    """
    Функция-связка для показа загрузочного и основного окон приложения.
    Запускает показа загрузочного окна приложения и про его закрытии показывает
    основное окно приложения.

    :return: None
    """

    Rich.debug_log("Запуск приложения с загрузочным окном")

    LoadingWindow = MyLoadingWindow()
    LoadingWindow.show()
    Rich.print_spacer()

    _main_win = None

    def on_loading_closed() -> None:
        """
        Функция для показа основного окна приложения.
        Скрывает загрузочное окно при показе основного окна приложения.

        :return: None
        """

        Rich.print_spacer()
        LoadingWindow.hide()
        Rich.exit_log("Загрузочное окно скрыто")
        Rich.enter_log("Показ главного окна")
        global _main_win
        _main_win = MainWindow()
        _main_win.show()

    LoadingWindow.closed.connect(on_loading_closed)


def start_without_loading_window() -> None:
    """
    Функция для запуска приложения буз загрузочного окна

    :return: None
    """

    Rich.debug_log("Запуск приложения без загрузочного окна")
    MainWin = MainWindow()

    Rich.enter_log("Показ главного окна")
    MainWin.show()


def run_app() -> None:
    """
    Функция запуска работы приложения.
    Создаёт и запускает окно приложения, инициализирует чтение настроек.

    :return: None
    """
    Settings.print_settings()
    Rich.print_spacer()

    App = QApplication(sys.argv)
    # icon_path = Path('resources/images/icons/icon-pdf-maker-255-size.ico')
    # App.setWindowIcon(QIcon(f"{icon_path.as_posix()}"))

    if Settings.get_flag_show_loading_window():
        Rich.debug_log("Показ загрузочного окна разрешён")
        Rich.print_spacer()
        start_with_loading_window()
    else:
        Rich.debug_log("Показ загрузочного окна запрещен")
        Rich.print_spacer()
        start_without_loading_window()

    sys.exit(App.exec())


def main() -> None:
    """
    Главная функция для запуска основных событий в ```if __name__ == '__main__'```

    :return:None
    """
    run_app()


if __name__ == "__main__":
    main()
