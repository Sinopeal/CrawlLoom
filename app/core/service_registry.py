from collections.abc import Iterable
from typing import TypeVar, cast

from loguru import logger

from app.core.base_service import BaseService

ServiceT = TypeVar("ServiceT", bound=BaseService)


class ServiceRegistry:
    """Application-scoped registry of concrete crawling services."""

    def __init__(self, services: Iterable[BaseService] = ()) -> None:
        self._services: list[BaseService] = []
        self._by_type: dict[type[BaseService], BaseService] = {}
        for service in services:
            self.add(service)

    def add(self, service: ServiceT) -> ServiceT:
        service_type = type(service)
        if service_type in self._by_type:
            raise ValueError(f"Service already registered: {service_type.__name__}")
        self._by_type[service_type] = service
        self._services.append(service)
        return service

    def get(self, service_type: type[ServiceT]) -> ServiceT:
        service = self._by_type.get(service_type)
        if service is None:
            raise LookupError(f"Service is not registered: {service_type.__name__}")
        return cast(ServiceT, service)

    async def startup(self) -> None:
        for service in self._services:
            await service.startup()

    async def aclose(self) -> None:
        try:
            for service in reversed(self._services):
                try:
                    await service.aclose()
                except Exception as e:
                    logger.error(f"Close service {service.name} failed: {e}")
        finally:
            self._services.clear()
            self._by_type.clear()
