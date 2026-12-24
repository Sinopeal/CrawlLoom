import multiprocessing
from typing import Type

from gunicorn.glogging import Logger

from app.core.settings import settings
from app.core.log import GunicornLoguruLogger

daemon: bool = False
bind: str = "0.0.0.0:6005"
worker_class: str = "uvicorn.workers.UvicornWorker"
workers: int = multiprocessing.cpu_count()
worker_connections: int = 1000
logger_class: Type[Logger] = GunicornLoguruLogger
pidfile: str = f"{settings.log_path}" + "/gunicorn.pid"
