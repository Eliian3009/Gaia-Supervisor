"""Routers package - modularisation de supervisor.py"""
from .faces import router as faces_router
from .voice import router as voice_router

__all__ = ["faces_router", "voice_router"]