"""
Модуль exif extractor для парсинга метаданных фотогрфий.
"""
from __future__ import annotations

from pathlib import Path
from typing import List
import hashlib
from datetime import datetime

from PIL import Image, ExifTags

from services.image_worker.metadata_parser.data_models import ImageMetaData
from utils.output_rich import Rich

class ExifExtractor:
    """
    Класс для сбора метаднных фотографии.
    Может обрабатывать целые папки с фотографиями или отдельные снимки

    Атрибуты:
    ----

    :ivar images_metadata: Список с собранными метаданными из
     фотографий, которые принял класс-парсер
    """
    images_metadata: List[ImageMetaData]|None = None
    list_of_allowed_extensions: List[str]|None = None

    def __init__(self):
        self.images_metadata = []
        self.list_of_allowed_extensions = [
            # Распространённые растровые форматы фотографий
            "jpg", "jpeg", "png", "tif", "tiff", "bmp", "gif", "webp",
            "heic", "heif", "avif", "jxl",

            # RAW-форматы
            "cr2", "cr3", "crw",       # Canon
            "nef", "nrw",              # Nikon
            "arw", "srf", "sr2",       # Sony
            "raf",                     # Fujifilm
            "orf",                     # Olympus / OM System
            "rw2",                     # Panasonic
            "pef",                     # Pentax
            "dng",                     # Adobe / Leica / Pentax / Samsung
            "x3f",                     # Sigma
            "3fr", "fff",              # Hasselblad
            "iiq",                     # Phase One
            "mos", "mrw",              # Leaf / Minolta
            "raw",
        ]

    def accept_img(self, list_paths: list[str|Path]) -> None:
        """
        Метод для последовательного получения метаданных из всех изображений,
        хранящихся в папке

        :param list_paths: список с путями к изображениям, которые нужно обработать

        :return: None
        """
        if list_paths and len(list_paths) > 0:
            for image_path in list_paths:
                path = Path(image_path)
                expansion = self.get_expansion(path)
                if expansion == "unknown-expansion":
                    Rich.debug_log(f"Пропущен файл с неизвестным расширением: {path}")
                    continue

                if (self.list_of_allowed_extensions
                        and expansion not in self.list_of_allowed_extensions):
                    Rich.warning_log(f"Файл с расширением '{expansion}' не входит в "
                                     f"список разрешённых разрешений -> пропуск файла "
                                     f"{path}")
                    continue

                try:
                    metadata = self._parse_file(path, expansion)
                    self.images_metadata.append(metadata)
                except Exception as e:
                    Rich.warning_log(f"Ошибка парсинга файла {path.name}: {e}")

    def accept_folder(self, folder_path: str|Path) -> None:
        """
        Метод для сбора списка путей ко всем изображениям, содержащимся к папке
        и вызывает метод сбора метаданных по собранному списку путей

        :param folder_path: путь к папке

        :return: None
        """
        folder = Path(folder_path)
        if not folder.is_dir():
            Rich.warning_log(f"Папка не найдена: {folder_path}")
            return

        list_paths = []
        for file in folder.iterdir():
            if file.is_file():
                list_paths.append(file)
        self.accept_img(list_paths)

    def _parse_file(self, image_path: str|Path, expansion: str) -> ImageMetaData:
        """
        Метод для парсинга метеданных фотографии

        :param image_path: путь к изображению

        :param expansion: расширение файла

        :return: ImageMetaData - объект с метаданными фото
        """
        path = Path(image_path)
        stat = path.stat()

        file_size_mib = stat.st_size / (1024*1024)
        file_hash = self._compute_hash(path)

        width = 0
        height = 0
        exif_dict = {}
        shot_time = None

        try:
            with Image.open(path) as img:
                width, height = img.size
                raw_exif = img.getexif()
                if raw_exif:
                    exif_dict = {ExifTags.TAGS.get(k, k): v for k, v in raw_exif.items()}
                    shot_time = self._parse_exif_datetime(
                        exif_dict.get("DateTimeOriginal")
                        or exif_dict.get("DateTime")
                    )
        except Exception as e:
            Rich.warning_log(f"Не удалось прочитать метаданные изображения"
                             f" {path.name}: {e}")

        megapixels = round(width * height / 1_000_000, 2) if width and height else 0.0

        side_ratio, aspect_ratio = self._calc_aspect_ratio(width, height)

        return ImageMetaData(
            file_path=str(path),
            file_hash=file_hash,
            file_name=path.name,
            expansion=expansion,
            file_size=round(file_size_mib, 3),
            resolution=f"{width}x{height}",
            width=width,
            height=height,
            megapixels=megapixels,
            author=exif_dict.get("Artist"),
            shot_time=shot_time,
            iso=exif_dict.get("ISOSpeedRatings"),
            shutter_speed=str(exif_dict.get("ExposureTime")) if exif_dict.get("ExposureTime") else None,
            compensation_exposition=exif_dict.get("ExposureBiasValue"),
            metering_mode=exif_dict.get("MeteringMode"),
            aperture=exif_dict.get("FNumber"),
            focal_length=exif_dict.get("FocalLength"),
            focal_length_35mm=exif_dict.get("FocalLengthIn35mmFilm"),
            camera_mode=exif_dict.get("ExposureProgram"),
            color_space=exif_dict.get("ColorSpace"),
            side_ratio=side_ratio,
            aspect_ratio=aspect_ratio,
            white_balance=exif_dict.get("WhiteBalance"),
            flash=bool(exif_dict.get("Flash")) if "Flash" in exif_dict else None,
            orientation=str(exif_dict.get("Orientation")) if exif_dict.get("Orientation") else None,
            camera_type=None,  # вычислять позже по модели
            camera_producer=exif_dict.get("Make"),
            camera_model=exif_dict.get("Model"),
            camera_model_raw=exif_dict.get("Model"),
            lens_producer=None,  # в EXIF обычно нет отдельного поля
            lens_model=exif_dict.get("LensModel"),
            lens_focal_length=str(exif_dict.get("LensInfo")) if exif_dict.get("LensInfo") else None,
            raw_exif=exif_dict,
        )

    def get_expansion(self, image_path: str|Path) -> str:
        """
        Метод для получения расширения изображения

        :param image_path: путь к изображению

        :return: вернёт расширение изображения или unknown-expansion, если возникнет
         ошибка определения расширения
        """
        try:
            if not image_path:
                Rich.debug_log(f"Пути к изображению не существует ({image_path})")
                return "unknown-expansion"

            path = Path(image_path)
            if not path.is_file():
                Rich.warning_log(f"Файл не найден: {image_path}")
                return "unknown-expansion"

            if image_path:
                path = Path(image_path)
                # пробуем определить расширение изображения по суффиксу файла
                suffix = path.suffix.lower().lstrip(".")
                if (not self.list_of_allowed_extensions is None and
                        suffix in self.list_of_allowed_extensions):
                    if suffix == "jpeg":
                        return "jpg"
                    else:
                        return suffix
                else:
                    # Если не удалось определить расширение по суффиксу файла, пробуем
                    # прочитать сигнатуру файла и установить по ней расширение
                    try:
                        with path.open("rb") as f:
                            head = f.read(16)
                    except OSError:
                        return "unknown-expansion"

                    if head.startswith(b"\xff\xd8\xff"):
                        return "jpg"
                    if head.startswith(b"\x89PNG\r\n\x1a\n"):
                        return "png"
                    if head[:4] in (b"II*\x00", b"MM\x00*"):
                        return "tiff"
                    return "unknown-expansion"
            else:
                Rich.warning_log(f"Пути к изображению не существует ({image_path})")
                return "unknown-expansion"
        except (ValueError, TypeError):
            Rich.debug_log("Ошибка опредения расширения")
            return "unknown-expansion"

    @staticmethod
    def _compute_hash(path: Path) -> str:
        """
        Метод для вычисления хэша файла
        SHA-256 хеш файла, читаем блоками.

        :param path: путь к файлу

        :return: стоку с вычиленным хэшем файла
        """
        h = hashlib.sha256()
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
        return h.hexdigest()

    @staticmethod
    def _parse_exif_datetime(value: str | None) -> datetime | None:
        """
        Метод для определения времени парсинга
        EXIF-дата: 'YYYY:MM:DD HH:MM:SS'.

        Разбирает строку даты/времени из EXIF в объект datetime.

        EXIF хранит дату в формате ``'YYYY:MM:DD HH:MM:SS'`` (с двоеточиями
        в дате, а не с дефисами). Метод приводит значение к строке, обрезает
        пробелы и парсит. Если значение пустое, имеет неверный тип или не
        соответствует формату — возвращает ``None``, исключений не бросает.

        :param value: сырое значение из EXIF (обычно ``str``) или ``None``.
         Например: ``'2026:12:29 18:30:00'``.

        :return: объект ``datetime`` с датой и временем снимка или ``None``,
         если значение отсутствует или не распарсилось.
        """
        if not value:
            return None
        try:
            return datetime.strptime(str(value).strip(), "%Y:%m:%d %H:%M:%S")
        except (ValueError, TypeError):
            return None

    @staticmethod
    def _calc_aspect_ratio(width: int, height: int) -> tuple[str, float | None]:
        """
        Метод для вычисления соотношения сторон фотографии.

        :param width: ширина изображения в пикселах
        :param height: высота изображения в пикселах

        :return: Возвращает метку ('3:2', '4:5', 'custom') и числовое соотношение
         в кортеже
        """
        if not width or not height:
            return "custom", None
        ratio = width / height
        popular = {
            "1:1": 1.0,
            "4:3": 4 / 3,
            "3:2": 3 / 2,
            "16:9": 16 / 9,
            "5:4": 5 / 4,
            "4:5": 4 / 5,
            "2:3": 2 / 3,
            "3:4": 3 / 4,
        }
        for label, val in popular.items():
            if abs(ratio - val) < 0.02:
                return label, round(ratio, 3)
        return "custom", round(ratio, 3)
