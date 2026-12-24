from motor.motor_asyncio import AsyncIOMotorClient
from redis.asyncio import Redis
from redis.asyncio.cluster import ClusterNode, RedisCluster
from redis.asyncio.sentinel import Sentinel

from app.core.settings import settings


def build_redis() -> Redis | RedisCluster:
    if settings.redis_mode == "sentinel":
        sentinel = Sentinel(settings.redis_sentinels, socket_timeout=1)
        return sentinel.master_for(
            service_name=settings.redis_master_name,
            password=settings.redis_password,
            socket_connect_timeout=1,
            socket_timeout=5,
        )
    if settings.redis_mode == "cluster":
        return RedisCluster(
            startup_nodes=[ClusterNode(host, port) for host, port in settings.redis_cluster_nodes],
            password=settings.redis_password or None,
            socket_connect_timeout=1,
            socket_timeout=5,
        )
    return Redis.from_url(
        settings.redis_url,
        socket_connect_timeout=1,
        socket_timeout=5,
    )


def build_mongo() -> AsyncIOMotorClient:
    return AsyncIOMotorClient(**settings.mongo_config)
