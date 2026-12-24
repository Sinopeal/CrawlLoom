import os
import sys
from pathlib import Path
from typing import Any, Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.utils.proxy import Proxy


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        arbitrary_types_allowed=True,
    )

    auth_string: set[str] = Field(default_factory=set)

    redis_mode: Literal["sentinel", "cluster", "standalone"] = "sentinel"
    redis_sentinels: list[tuple[str, int]] = Field(
        default_factory=lambda: [("127.0.0.1", 26379)]
    )
    redis_master_name: str = "master"
    redis_cluster_nodes: list[tuple[str, int]] = Field(
        default_factory=lambda: [("127.0.0.1", 7000)]
    )
    redis_url: str = "redis://127.0.0.1:6379/0"
    redis_password: str = ""
    requests_key: str = "crawler:requests"
    requests_limit: int = 2000000

    mongo_telemetry_enabled: bool = False
    mongo_config: dict[str, Any] = Field(
        default_factory=lambda: {
            "host": "mongodb://127.0.0.1:27017",
            "maxPoolSize": 10,
            "minPoolSize": 2,
            "heartbeatFrequencyMS": 60000,
        }
    )
    request_timeout: int = 10
    mongo_batch_size: int = 1000
    mongo_flush_interval: int = 60
    db_name: str = "Crawlers"

    proxy_url: str = "http://username:password@127.0.0.1:8080"

    log_level: str = "INFO"
    log_format: str = "{time:YYYY-MM-DD HH:mm:ss.SSS} | {process} | {level: <8} | {message}"
    debug_log_format: str = "{time:YYYY-MM-DD HH:mm:ss.SSS} | {process} | {level: <8} | {name}:{function}:{line} | {message}"

    root_path: Path = Path.cwd()
    log_path: Path = Path.cwd() / "logs"

    @property
    def proxy(self) -> Proxy:
        return Proxy.from_str(self.proxy_url)

    @classmethod
    def load(cls):
        instance = cls()
        instance.root_path = Path(os.path.dirname(sys.modules[cls.__module__].__file__)).parent
        instance.log_path = instance.root_path / "logs"
        instance.log_path.mkdir(parents=True, exist_ok=True)
        return instance


settings = Settings.load()
