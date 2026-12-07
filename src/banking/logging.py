import logging

import structlog

from banking.config import Settings


def configure_logging(settings: Settings) -> None:
    """Log JSON via structlog; nível por LOG_LEVEL e app_env em toda linha."""
    level = logging.getLevelNamesMapping()[settings.log_level]
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso", utc=True),
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(level),
        cache_logger_on_first_use=False,
    )
    structlog.contextvars.bind_contextvars(app_env=settings.app_env)
