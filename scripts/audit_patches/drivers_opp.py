"""Per-folder kernel audit patches for drivers/opp."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/opp."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/opp/core.c",
        "/* COS17_OPP_GENPD_OOM_FIX */",
        "core.c set -ENOMEM on genpd_virt_devs OOM in dev_pm_opp_attach_genpd",
        [
            (
                "\topp_table->genpd_virt_devs = kcalloc(opp_table->required_opp_count,\n"
                "\t\t\t\t\t     sizeof(*opp_table->genpd_virt_devs),\n"
                "\t\t\t\t\t     GFP_KERNEL);\n"
                "\tif (!opp_table->genpd_virt_devs)\n"
                "\t\tgoto unlock;\n",
                "\topp_table->genpd_virt_devs = kcalloc(opp_table->required_opp_count,\n"
                "\t\t\t\t\t     sizeof(*opp_table->genpd_virt_devs),\n"
                "\t\t\t\t\t     GFP_KERNEL);\n"
                "\tif (!opp_table->genpd_virt_devs) {\n"
                "\t\tret = -ENOMEM; /* COS17_OPP_GENPD_OOM_FIX */\n"
                "\t\tgoto unlock;\n"
                "\t}\n",
            ),
        ],
    )
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/opp/of.c",
        "/* COS17_OPP_OF_REQ_TABLES_FIX */",
        "of.c handle negative of_count_phandle_with_args and defer of_node_put past %pOF",
        [
            (
                "\tcount = of_count_phandle_with_args(np, \"required-opps\", NULL);\n"
                "\tif (!count)\n"
                "\t\tgoto put_np;\n",
                "\tcount = of_count_phandle_with_args(np, \"required-opps\", NULL);\n"
                "\tif (count <= 0) /* COS17_OPP_OF_REQ_TABLES_FIX */\n"
                "\t\tgoto put_np;\n",
            ),
            (
                "\t\trequired_opp_tables[i] = _find_table_of_opp_np(required_np);\n"
                "\t\tof_node_put(required_np);\n"
                "\n"
                "\t\tif (IS_ERR(required_opp_tables[i]))\n"
                "\t\t\tgoto free_required_tables;\n"
                "\n"
                "\t\t/*\n"
                "\t\t * We only support genpd's OPPs in the \"required-opps\" for now,\n"
                "\t\t * as we don't know how much about other cases. Error out if the\n"
                "\t\t * required OPP doesn't belong to a genpd.\n"
                "\t\t */\n"
                "\t\tif (!required_opp_tables[i]->is_genpd) {\n"
                "\t\t\tdev_err(dev, \"required-opp doesn't belong to genpd: %pOF\\n\",\n"
                "\t\t\t\trequired_np);\n"
                "\t\t\tgoto free_required_tables;\n"
                "\t\t}\n",
                "\t\trequired_opp_tables[i] = _find_table_of_opp_np(required_np);\n"
                "\n"
                "\t\tif (IS_ERR(required_opp_tables[i])) {\n"
                "\t\t\tof_node_put(required_np);\n"
                "\t\t\tgoto free_required_tables;\n"
                "\t\t}\n"
                "\n"
                "\t\t/*\n"
                "\t\t * We only support genpd's OPPs in the \"required-opps\" for now,\n"
                "\t\t * as we don't know how much about other cases. Error out if the\n"
                "\t\t * required OPP doesn't belong to a genpd.\n"
                "\t\t */\n"
                "\t\tif (!required_opp_tables[i]->is_genpd) {\n"
                "\t\t\tdev_err(dev, \"required-opp doesn't belong to genpd: %pOF\\n\",\n"
                "\t\t\t\trequired_np);\n"
                "\t\t\tof_node_put(required_np);\n"
                "\t\t\tgoto free_required_tables;\n"
                "\t\t}\n"
                "\t\tof_node_put(required_np);\n",
            ),
        ],
    )
