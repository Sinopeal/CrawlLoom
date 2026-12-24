import hashlib
import os
import random
import string
import time
import base64
import re


def generate_random_string(length: int = 15, available_characters: str = None):
    # 如果没有指定可用字符，则使用默认字符
    if available_characters is None:
        available_characters = string.ascii_lowercase + string.digits

    # 随机选择字符并生成字符串
    random_string = "".join(random.choice(available_characters) for _ in range(length))

    return random_string


def md5_hash(*args):
    m = hashlib.md5()
    for arg in args:
        m.update(str(arg).encode())

    return m.hexdigest()


def encode_w(geo_location: str) -> str:
    """
    Canonical location must be from the list at
    """
    ascii_map = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
    len_bytes = ascii_map[len(geo_location)]
    location = (
        base64.urlsafe_b64encode(bytes(geo_location, "ascii")).decode().strip("=")
    )
    return f"w+CAIQICI{len_bytes}{location}"


def change_timezone(tz: str):
    """
    修改进程的时区，仅linux系统可用
    """
    os.environ['TZ'] = tz
    time.tzset()