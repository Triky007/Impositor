"""
Logger simplificado para Impositor.
"""
import logging
from datetime import datetime

logger = logging.getLogger("impositor")
logger.setLevel(logging.INFO)

if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)


def log_info(msg: str):
    logger.info(msg)


def log_error(msg: str):
    logger.error(f"❌ {msg}")


def log_warning(msg: str):
    logger.warning(f"⚠️ {msg}")
