"""Gaia offline integration adapters (no full vendor monorepos)."""
from core.integrations_registry import get_integration, list_integrations, status

__all__ = ["list_integrations", "get_integration", "status"]
