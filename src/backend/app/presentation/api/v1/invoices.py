"""Compatibility import for the authenticated invoice and billing routes."""

from app.presentation.api.v1.billing import router

__all__ = ["router"]
