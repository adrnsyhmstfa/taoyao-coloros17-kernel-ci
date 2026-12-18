"""Per-folder kernel audit patches for drivers/pci/controller."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/pci/controller."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/pci/controller/pci-msm.c",
        "/* COS17_PCI_MSM_I2C_OF_PUT_FIX */",
        "pci-msm.c release of_node/i2c_client_node refcounts and guard negative rc_idx/rc_index",
        [
            (
                "\tstruct device_node *of_node, *i2c_client_node;\n"
                "\tstruct device *dev = &pcie_dev->pdev->dev;\n"
                "\tstruct pcie_i2c_ctrl *i2c_ctrl = &pcie_dev->i2c_ctrl;\n\n"
                '\tof_node = of_parse_phandle(dev->of_node, "pcie-i2c-phandle", 0);\n'
                "\tif (!of_node) {\n"
                '\t\tPCIE_DBG(pcie_dev, "PCIe: RC%d: No i2c phandle found\\n",\n'
                "\t\t\t pcie_dev->rc_idx);\n"
                "\t\treturn 0;\n"
                "\t} else {\n"
                "\t\tif (!i2c_ctrl->client) {\n"
                '\t\t\tPCIE_DBG(pcie_dev, "PCIe: RC%d: No i2c probe yet\\n",\n'
                "\t\t\t\t pcie_dev->rc_idx);\n"
                "\t\t\treturn -EPROBE_DEFER;\n"
                "\t\t}\n"
                "\t}\n\n"
                '\ti2c_client_node = of_get_child_by_name(of_node, "pcie_i2c_ctrl");\n'
                "\tif (!i2c_client_node) {\n"
                "\t\tPCIE_ERR(pcie_dev,\n"
                '\t\t\t "PCIe: RC%d: No i2c slave node phandle found\\n",\n'
                "\t\t\t pcie_dev->rc_idx);\n"
                "\t\treturn 0;\n"
                "\t}",
                "\tstruct device_node *of_node, *i2c_client_node = NULL; /* COS17_PCI_MSM_I2C_OF_PUT_FIX */\n"
                "\tstruct device *dev = &pcie_dev->pdev->dev;\n"
                "\tstruct pcie_i2c_ctrl *i2c_ctrl = &pcie_dev->i2c_ctrl;\n\n"
                '\tof_node = of_parse_phandle(dev->of_node, "pcie-i2c-phandle", 0);\n'
                "\tif (!of_node) {\n"
                '\t\tPCIE_DBG(pcie_dev, "PCIe: RC%d: No i2c phandle found\\n",\n'
                "\t\t\t pcie_dev->rc_idx);\n"
                "\t\treturn 0;\n"
                "\t} else {\n"
                "\t\tif (!i2c_ctrl->client) {\n"
                '\t\t\tPCIE_DBG(pcie_dev, "PCIe: RC%d: No i2c probe yet\\n",\n'
                "\t\t\t\t pcie_dev->rc_idx);\n"
                "\t\t\tof_node_put(of_node);\n"
                "\t\t\treturn -EPROBE_DEFER;\n"
                "\t\t}\n"
                "\t}\n\n"
                '\ti2c_client_node = of_get_child_by_name(of_node, "pcie_i2c_ctrl");\n'
                "\tif (!i2c_client_node) {\n"
                "\t\tPCIE_ERR(pcie_dev,\n"
                '\t\t\t "PCIe: RC%d: No i2c slave node phandle found\\n",\n'
                "\t\t\t pcie_dev->rc_idx);\n"
                "\t\tof_node_put(of_node);\n"
                "\t\treturn 0;\n"
                "\t}",
            ),
            (
                "\t\ti2c_ctrl->dump_regs = devm_kzalloc(dev, size, GFP_KERNEL);\n"
                "\t\tif (!i2c_ctrl->dump_regs)\n"
                "\t\t\treturn -ENOMEM;",
                "\t\ti2c_ctrl->dump_regs = devm_kzalloc(dev, size, GFP_KERNEL);\n"
                "\t\tif (!i2c_ctrl->dump_regs) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto out_put;\n"
                "\t\t}",
            ),
            (
                "\t\ti2c_ctrl->reg_update = devm_kzalloc(dev, size, GFP_KERNEL);\n"
                "\t\tif (!i2c_ctrl->reg_update)\n"
                "\t\t\treturn -ENOMEM;",
                "\t\ti2c_ctrl->reg_update = devm_kzalloc(dev, size, GFP_KERNEL);\n"
                "\t\tif (!i2c_ctrl->reg_update) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto out_put;\n"
                "\t\t}",
            ),
            (
                "\t\ti2c_ctrl->switch_reg_update = devm_kzalloc(dev, size, GFP_KERNEL);\n"
                "\t\tif (!i2c_ctrl->switch_reg_update)\n"
                "\t\t\treturn -ENOMEM;\n\n"
                "\t\ti2c_ctrl->switch_reg_update_count = size / sizeof(*i2c_ctrl->switch_reg_update);\n\n"
                "\t\tret = of_property_read_u32_array(i2c_client_node,\n"
                '\t\t\t\t\t\t"switch_reg_update",\n'
                "\t\t\t\t\t\t(unsigned int *)i2c_ctrl->switch_reg_update,\n"
                "\t\t\t\t\t\tsize/sizeof(i2c_ctrl->switch_reg_update->offset));\n"
                "\t\tif (ret)\n"
                "\t\t\ti2c_ctrl->switch_reg_update_count = 0;\n"
                "\t}\n"
                "\t\treturn 0;\n"
                "}",
                "\t\ti2c_ctrl->switch_reg_update = devm_kzalloc(dev, size, GFP_KERNEL);\n"
                "\t\tif (!i2c_ctrl->switch_reg_update) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto out_put;\n"
                "\t\t}\n\n"
                "\t\ti2c_ctrl->switch_reg_update_count = size / sizeof(*i2c_ctrl->switch_reg_update);\n\n"
                "\t\tret = of_property_read_u32_array(i2c_client_node,\n"
                '\t\t\t\t\t\t"switch_reg_update",\n'
                "\t\t\t\t\t\t(unsigned int *)i2c_ctrl->switch_reg_update,\n"
                "\t\t\t\t\t\tsize/sizeof(i2c_ctrl->switch_reg_update->offset));\n"
                "\t\tif (ret)\n"
                "\t\t\ti2c_ctrl->switch_reg_update_count = 0;\n"
                "\t}\n"
                "\tret = 0;\n"
                "out_put:\n"
                "\tof_node_put(i2c_client_node);\n"
                "\tof_node_put(of_node);\n"
                "\treturn ret;\n"
                "}",
            ),
            (
                "\tif (rc_idx >= MAX_RC_NUM)\n"
                "\t\tgoto out;",
                "\tif (rc_idx < 0 || rc_idx >= MAX_RC_NUM) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}",
            ),
            (
                "\tif (rc_index >= MAX_RC_NUM) {",
                "\tif (rc_index < 0 || rc_index >= MAX_RC_NUM) {",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/pci/controller/dwc/pcie-al.c",
        "/* COS17_PCIE_AL_PTR_LEAK_FIX */",
        "pcie-al.c replace raw %px with hashed %p in dev_dbg",
        [
            (
                '\tdev_dbg(pci->dev, "%d-byte config read from %04x:%02x:%02x.%d offset 0x%x (pci_addr: 0x%px) - val:0x%x\\n",',
                '\tdev_dbg(pci->dev, "%d-byte config read from %04x:%02x:%02x.%d offset 0x%x (pci_addr: %p) - val:0x%x\\n", /* COS17_PCIE_AL_PTR_LEAK_FIX */',
            ),
            (
                '\tdev_dbg(pci->dev, "%d-byte config write to %04x:%02x:%02x.%d offset 0x%x (pci_addr: 0x%px) - val:0x%x\\n",',
                '\tdev_dbg(pci->dev, "%d-byte config write to %04x:%02x:%02x.%d offset 0x%x (pci_addr: %p) - val:0x%x\\n",',
            ),
        ],
    )
