"""Logging configuration."""
from __future__ import annotations

import logging
import sys


def configure_logging(level: str = "INFO") -> None:
    """Configures the root logger.

    Input:
        level: Log level name (INFO, DEBUG, WARNING, ERROR).
    """
    try:
        logging.basicConfig(
            level=level.upper(),
            format="%(asctime)s %(levelname)s %(name)s - %(message)s",
            datefmt="%Y-%m-%dT%H:%M:%S%z",
            stream=sys.stdout,
            force=True,
        )
    except Exception:
        logging.basicConfig(level="INFO")
        logging.getLogger(__name__).exception("Logging setup failed; using basicConfig defaults")
