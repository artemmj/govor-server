import logging.config

from app.settings import settings


def setup_logging() -> None:
    _format = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"

    logging.config.dictConfig({
        "version": 1,
        # важно: не глушить логгеры, созданные до конфига
        "disable_existing_loggers": False,
        "formatters": {
            "default": {
                "format": _format,
            },
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "stream": "ext://sys.stdout",
                "formatter": "default",
            },
        },
        "loggers": {
            # uvicorn пишет через root: один формат, без своих хендлеров
            "uvicorn": {"handlers": [], "propagate": True},
            "uvicorn.error": {"handlers": [], "propagate": True},
            "uvicorn.access": {"handlers": [], "propagate": True},
        },
        "root": {"level": settings.log_level.upper(), "handlers": ["console"]},
    })
