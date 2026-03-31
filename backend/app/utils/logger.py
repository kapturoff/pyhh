"""Утилита для создания цветного логгера.

Каждый модуль вызывает ``get_logger(__name__)`` и получает логгер
с уникальным именем и цветным форматированием для терминала.
"""

import logging


class _ColorFormatter(logging.Formatter):
    """Форматтер с ANSI-цветами по уровню сообщения."""

    _grey = "\x1b[38;20m"
    _blue = "\x1b[34;20m"
    _yellow = "\x1b[33;20m"
    _red = "\x1b[31;20m"
    _bold_red = "\x1b[31;1m"
    _reset = "\x1b[0m"

    _TEMPLATE = "%(asctime)s - %(name)s - %(levelname)s: %(message)s"

    _FORMATS = {
        logging.DEBUG: _grey + _TEMPLATE + _reset,
        logging.INFO: _blue + _TEMPLATE + _reset,
        logging.WARNING: _yellow + _TEMPLATE + _reset,
        logging.ERROR: _red + _TEMPLATE + _reset,
        logging.CRITICAL: _bold_red + _TEMPLATE + _reset,
    }

    def format(self, record: logging.LogRecord) -> str:
        log_fmt = self._FORMATS.get(record.levelno, self._TEMPLATE)
        return logging.Formatter(log_fmt).format(record)


def get_logger(name: str) -> logging.Logger:
    """
    Возвращает логгер с цветным StreamHandler для указанного имени.

    Повторные вызовы с одним именем возвращают тот же экземпляр
    без добавления дублирующих обработчиков.

    Пример::

        logger = get_logger(__name__)
        logger.info("Запуск сервиса")
    """

    logger = logging.getLogger(name)

    if not logger.handlers:
        logger.setLevel(logging.DEBUG)

        handler = logging.StreamHandler()
        handler.setFormatter(_ColorFormatter())

        logger.addHandler(handler)

        # Не передаём записи родительскому логгеру, чтобы избежать дублей.
        logger.propagate = False

    return logger
