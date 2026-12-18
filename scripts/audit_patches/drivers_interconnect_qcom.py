"""Per-folder kernel audit patches for drivers/interconnect/qcom."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/interconnect/qcom."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/interconnect/qcom/bcm-voter.c",
        "/* COS17_BCM_VOTER_OF_NODE_PUT_FIX */",
        "bcm-voter.c release of_parse_phandle refcount in of_bcm_voter_get",
        [
            (
                '\tnode = of_parse_phandle(np, "qcom,bcm-voters", idx);\n\n'
                "\tlist_for_each_entry(temp, &bcm_voters, voter_node) {\n"
                "\t\tif (temp->np == node) {\n"
                "\t\t\tvoter = temp;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n\n"
                "\treturn voter;",
                '\tnode = of_parse_phandle(np, "qcom,bcm-voters", idx);\n\n'
                "\tlist_for_each_entry(temp, &bcm_voters, voter_node) {\n"
                "\t\tif (temp->np == node) {\n"
                "\t\t\tvoter = temp;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tof_node_put(node); /* COS17_BCM_VOTER_OF_NODE_PUT_FIX */\n\n"
                "\treturn voter;",
            ),
        ],
    )
