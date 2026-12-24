import logging
import sys

from loguru import logger

from app.core.settings import settings


class InterceptHandler(logging.Handler):
    def emit(self, record):
        loguru_level = logger.level(record.levelname).name
        frame, depth = logging.currentframe(), 2
        while frame.f_code.co_filename == logging.__file__:
            frame = frame.f_back
            depth += 1

        logger.bind(access=True if record.name == "uvicorn.access" else False).opt(
            depth=depth, exception=record.exc_info
        ).log(loguru_level, record.getMessage())


if sys.platform in ("linux", "darwin"):
    from gunicorn.glogging import Logger

    class GunicornLoguruLogger(Logger):
        def setup(self, cfg):
            super().setup(cfg)
            self.access_log.handlers = [InterceptHandler()]
            self.error_log.handlers = [InterceptHandler()]
            logger.add(
                settings.log_path / "gunicorn-access.log",
                format=settings.log_format,
                level=settings.log_level,
                rotation="500 MB",
                retention="10 days",
                compression="zip",
                filter=lambda record: record["extra"].get("access", False),
                enqueue=True,
            )
            logger.add(
                settings.log_path / "application.log",
                format=settings.log_format,
                level=settings.log_level,
                rotation="500 MB",
                retention="10 days",
                compression="zip",
                filter=lambda record: not record["extra"].get("access", False),
                enqueue=True,
            )
            
            # 调试日志 - 开发环境使用
            if settings.log_level == "DEBUG":
                logger.add(
                    settings.log_path / "debug.log",
                    format=settings.debug_log_format,
                    level="DEBUG",
                    rotation="50 MB",
                    retention="7 days",
                    compression="zip",
                    filter=lambda record: not record["extra"].get("access", False),
                    enqueue=True,
                )

logging.getLogger("apscheduler").propagate = False
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.basicConfig(
    handlers=[
        InterceptHandler(),
    ],
    level=20,
)
