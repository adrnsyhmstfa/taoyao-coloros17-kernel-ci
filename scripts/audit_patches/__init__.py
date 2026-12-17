"""Modular per-folder kernel audit patches (post-199352c)."""

from typing import Callable


def apply_all_audit_patches(kroot: str, patch_file: Callable) -> None:
    """Apply all systematic per-folder kernel audit fixes in order."""
    # Wave 1 (techpack/*) and subsequent waves register here per folder.
    _ = (kroot, patch_file)
