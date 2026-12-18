"""Common helpers for post-199352c systematic per-folder kernel audit patches."""

import os
from typing import Callable, Iterable, Tuple


def apply_anchor_patch(
    kroot: str,
    patch_file: Callable,
    rel_path: str,
    marker: str,
    desc: str,
    pairs: Iterable[Tuple[str, str]],
) -> None:
    """Apply unique anchor replacements idempotently to a kernel file."""
    full_path = os.path.join(kroot, rel_path)
    if not os.path.exists(full_path):
        return

    def _xform(txt: str) -> str:
        if marker in txt:
            return txt
        for idx, (old, new) in enumerate(pairs, 1):
            cnt = txt.count(old)
            assert cnt == 1, f"{rel_path} ({desc}) pair {idx} count={cnt}"
            txt = txt.replace(old, new, 1)
        return txt

    patch_file(full_path, desc, _xform)
