"""Modular per-folder kernel audit patches (post-199352c)."""

from typing import Callable

from . import techpack_datarmnet


def apply_all_audit_patches(kroot: str, patch_file: Callable) -> None:
    """Apply all systematic per-folder kernel audit fixes in order."""
    techpack_datarmnet.apply(kroot, patch_file)
