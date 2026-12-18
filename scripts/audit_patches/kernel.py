"""Per-folder kernel audit patches for kernel."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in kernel."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "kernel/sched/walt/boost.c",
        "/* COS17_SCHED_WALT_BOOST_DT_PUT_FIX */",
        "boost.c release of_find_node_by_path refcount in sched_boost_parse_dt",
        [
            (
                "\tif (!of_property_read_string(sn, \"boost-policy\", &boost_policy)) {\n"
                "\t\tif (!strcmp(boost_policy, \"boost-on-big\"))\n"
                "\t\t\tboost_policy_dt = SCHED_BOOST_ON_BIG;\n"
                "\t\telse if (!strcmp(boost_policy, \"boost-on-all\"))\n"
                "\t\t\tboost_policy_dt = SCHED_BOOST_ON_ALL;\n"
                "\t}\n"
                "}\n",
                "\tif (!of_property_read_string(sn, \"boost-policy\", &boost_policy)) {\n"
                "\t\tif (!strcmp(boost_policy, \"boost-on-big\"))\n"
                "\t\t\tboost_policy_dt = SCHED_BOOST_ON_BIG;\n"
                "\t\telse if (!strcmp(boost_policy, \"boost-on-all\"))\n"
                "\t\t\tboost_policy_dt = SCHED_BOOST_ON_ALL;\n"
                "\t}\n"
                "\tof_node_put(sn); /* COS17_SCHED_WALT_BOOST_DT_PUT_FIX */\n"
                "}\n",
            ),
        ],
    )
