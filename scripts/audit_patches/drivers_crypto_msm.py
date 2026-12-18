"""Per-folder kernel audit patches for drivers/crypto/msm."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/crypto/msm."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/crypto/msm/qce50.c",
        "/* COS17_QCE50_OPEN_OOM_RC_FIX */",
        "qce50.c set *rc = -ENOMEM on OOM in qce_open",
        [
            (
                "\tpce_dev->iovec_vmem = kzalloc(pce_dev->iovec_memsize, GFP_KERNEL);\n"
                "\tif (pce_dev->iovec_vmem == NULL)\n"
                "\t\tgoto err_mem;\n\n"
                "\tpce_dev->dummyreq_in_buf = kzalloc(DUMMY_REQ_DATA_LEN, GFP_KERNEL);\n"
                "\tif (pce_dev->dummyreq_in_buf == NULL)\n"
                "\t\tgoto err_mem;",
                "\tpce_dev->iovec_vmem = kzalloc(pce_dev->iovec_memsize, GFP_KERNEL);\n"
                "\tif (pce_dev->iovec_vmem == NULL) { /* COS17_QCE50_OPEN_OOM_RC_FIX */\n"
                "\t\t*rc = -ENOMEM;\n"
                "\t\tgoto err_mem;\n"
                "\t}\n\n"
                "\tpce_dev->dummyreq_in_buf = kzalloc(DUMMY_REQ_DATA_LEN, GFP_KERNEL);\n"
                "\tif (pce_dev->dummyreq_in_buf == NULL) {\n"
                "\t\t*rc = -ENOMEM;\n"
                "\t\tgoto err_mem;\n"
                "\t}",
            ),
        ],
    )
