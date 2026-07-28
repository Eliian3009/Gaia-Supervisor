"""core package - modules internes Gaia-Supervisor"""
# Expose config via gaia_common
from .gaia_common import cfg, GAIA_BASE

__all__ = ["cfg", "GAIA_BASE"]