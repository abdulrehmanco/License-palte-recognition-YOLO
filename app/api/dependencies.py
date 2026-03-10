"""
FastAPI dependency injection utilities
"""
import logging
from typing import Generator
from app.core.models_loader import models_manager
from app.core.alpr import ALPRProcessor

logger = logging.getLogger(__name__)

# Global processor instance
_alpr_processor: ALPRProcessor = None


def get_alpr_processor() -> ALPRProcessor:
    """
    Get or create ALPR processor instance.
    Used as a dependency in FastAPI routes.
    """
    global _alpr_processor
    if _alpr_processor is None:
        _alpr_processor = ALPRProcessor()
    return _alpr_processor


def get_models_manager():
    """
    Get models manager instance.
    Used as a dependency in FastAPI routes.
    """
    return models_manager


async def check_models_loaded() -> bool:
    """
    Check if all models are loaded.
    Can be used as a dependency to verify models are ready.
    """
    if not models_manager.models_loaded:
        raise RuntimeError("Models are not loaded. Please initialize them first.")
    return True
