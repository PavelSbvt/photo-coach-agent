"""
Модуль для хранения хранения извлечённых из изображений метаданных
в объектах датаклассов
"""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class ImageMetaData:
    """
    Датакласс для хранения метаданых фото
    """
    # Информация о файле
    file_path: str
    """Путь к файлу"""
    file_hash: str
    """Хэш изображения"""
    file_name: str
    """Имя файла"""
    expansion: str
    """Расширение изображения"""
    file_size: float
    """Вес файла в MiB"""
    resolution: str
    """Разрешение изображения (например, '2000x3000')"""
    width: int
    """Ширина изображения в пикселах"""
    height: int
    """Высота изображения в пикселах"""
    megapixels: float
    """Количество мегапикселей в изображении (удобная метка)"""
    author: str|None
    """Автор снимка"""
    shot_time: datetime|None
    """Время снимка"""

    # Информация о настройках камеры
    iso: int|None
    """Настройка iso камеры в момент снимка"""
    shutter_speed: str|None
    """Затворная задержка (например, '1/8' или '1/400')"""
    compensation_exposition: float|None
    """Настройки конпенсации экспозиции"""
    metering_mode: str|None
    """Режим замера экспозиции"""
    aperture: float|None
    """Настройки диафрагмы"""
    focal_length: float|None
    """Фокусное расстояние объектива"""
    focal_length_35mm: float|None
    """Эквивалент фокусного расстояния объектива в 35 мм формат"""
    camera_mode: str|None
    """Режим съёмки камеры"""
    color_space: str|None
    """Цветовое пространство изображения"""
    side_ratio: str
    """
    Соотношение сторон (например, '4:5','2:3' или 'custom', 
    если соотношение не совпадает с популярными)
    """
    aspect_ratio: float | None
    """Числовое значение соотношения сторон (например, 1,5 или 1,25 и пр.)"""
    white_balance: str|None
    """Настройки баланса белого"""
    flash: bool|None
    """Использовалась ли вспышка"""
    orientation: str
    """Ориентация изображения (горизонтальная или вертикальная)"""

    # Информация об оборудовании
    camera_type: str|None
    """Тип камеры ('full-frame', 'crop' и др.)"""
    camera_producer: str|None
    """Производитель камеры"""
    camera_model: str|None
    """Модель камеры"""
    camera_model_raw: str | None
    """сырая строка модели из EXIF (например, 'Canon EOS R6')."""
    lens_producer: str|None
    """Произвожитель объектива"""
    lens_model: str|None
    """Модель объектива"""
    lens_focal_length: str|None
    """
    Диапазон фокусных расстояний объектива в миллиметрах 
    (например, '70-200' или '35')
    """

    # Системная информация о парсинге данных
    raw_exif: dict
    """Сырой словарь exif"""
    parsed_at: datetime = field(default_factory=datetime.now)
    """Время сбора информации"""
