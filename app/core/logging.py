from __future__ import annotations

import inspect
import logging
import time
from functools import wraps
from typing import Any, Callable

import structlog


def configure_logging(level: str = "INFO") -> None:
    logging.basicConfig(
        format="%(message)s",
        level=getattr(logging, level.upper(), logging.INFO),
    )

    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.stdlib.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer(),
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )


def get_logger(component: str = "app") -> structlog.stdlib.BoundLogger:
    return structlog.get_logger(component)


def logged_aspect(operation: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Aspect-style logging for cross-cutting service instrumentation."""

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        if inspect.iscoroutinefunction(func):

            @wraps(func)
            async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
                log = get_logger("aspect").bind(operation=operation, function=func.__name__)
                started = time.perf_counter()
                log.info("operation_started")
                try:
                    result = await func(*args, **kwargs)
                    log.info(
                        "operation_succeeded",
                        duration_ms=round((time.perf_counter() - started) * 1000, 2),
                    )
                    return result
                except Exception as exc:  # pragma: no cover
                    log.exception(
                        "operation_failed",
                        error=str(exc),
                        duration_ms=round((time.perf_counter() - started) * 1000, 2),
                    )
                    raise

            return async_wrapper

        @wraps(func)
        def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
            log = get_logger("aspect").bind(operation=operation, function=func.__name__)
            started = time.perf_counter()
            log.info("operation_started")
            try:
                result = func(*args, **kwargs)
                log.info(
                    "operation_succeeded",
                    duration_ms=round((time.perf_counter() - started) * 1000, 2),
                )
                return result
            except Exception as exc:
                log.exception(
                    "operation_failed",
                    error=str(exc),
                    duration_ms=round((time.perf_counter() - started) * 1000, 2),
                )
                raise

        return sync_wrapper

    return decorator
