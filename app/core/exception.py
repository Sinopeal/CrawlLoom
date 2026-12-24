class AppError(Exception):
    """Application base exception."""
    pass


# ── 4xx: 调用方错误 ──────────────────────────

class ClientError(AppError):
    """Client-side error (4xx)."""
    pass


class AuthError(ClientError):
    """Authentication failed → business code 40301."""
    pass


class RateLimitError(ClientError):
    """Rate limit exceeded → 429."""
    pass


class ResourceNotFoundError(ClientError):
    """Resource not found → business code 40401."""
    pass


class VideoNotExistError(ResourceNotFoundError):
    """Video resource does not exist."""
    pass


# ── 5xx: 服务端错误 ──────────────────────────

class ServerError(AppError):
    """Server-side error (5xx)."""
    pass


class CookiesError(ServerError):
    """Cookie pool related errors."""
    pass


class InsufficientCookiesError(CookiesError):
    """No available cookies in pool."""
    pass


class InvalidCookiesError(CookiesError):
    """Cookies were rejected by upstream."""
    pass


class IncompleteCookiesError(CookiesError):
    """Fetch response did not contain required cookie fields."""
    pass


class DataError(ServerError):
    """Data processing errors."""
    pass


class ParseError(DataError):
    """Failed to parse upstream response."""
    pass


class InvalidDataError(DataError):
    """Unexpected data structure from upstream."""
    pass


class MaxRecursionError(ServerError):
    """Recursion/retry limit exceeded."""
    pass
