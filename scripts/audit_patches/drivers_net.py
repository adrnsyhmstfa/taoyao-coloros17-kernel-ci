"""Per-folder kernel audit patches for drivers/net."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/net."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/net/wireless/cnss2/qmi.c",
        "/* COS17_CNSS2_QMI_ENOMEM_FIX */",
        "cnss2/qmi.c return -ENOMEM on p_qdss_trace_data OOM",
        [
            (
                "\tp_qdss_trace_data = kzalloc(total_size, GFP_KERNEL);\n"
                "\tif (!p_qdss_trace_data) {\n"
                "\t\tret = ENOMEM;\n"
                "\t\tgoto end;\n"
                "\t}\n",
                "\tp_qdss_trace_data = kzalloc(total_size, GFP_KERNEL);\n"
                "\tif (!p_qdss_trace_data) {\n"
                "\t\tret = -ENOMEM; /* COS17_CNSS2_QMI_ENOMEM_FIX */\n"
                "\t\tgoto end;\n"
                "\t}\n",
            ),
        ],
    )
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/net/wireless/cnss2/pci.c",
        "/* COS17_CNSS2_PCI_SMMU_NULL_FIX */",
        "cnss2/pci.c guard NULL iommu_domain before iommu_set_fault_handler BUG_ON",
        [
            (
                "\tret = of_property_read_string(of_node, \"qcom,iommu-dma\",\n"
                "\t\t\t\t      &iommu_dma_type);\n"
                "\tif (!ret && !strcmp(\"fastmap\", iommu_dma_type)) {\n"
                "\t\tcnss_pr_dbg(\"Enabling SMMU S1 stage\\n\");\n"
                "\t\tpci_priv->smmu_s1_enable = true;\n"
                "\t\tiommu_set_fault_handler(pci_priv->iommu_domain,\n"
                "\t\t\t\t\tcnss_pci_smmu_fault_handler, pci_priv);\n"
                "\t}\n",
                "\tret = of_property_read_string(of_node, \"qcom,iommu-dma\",\n"
                "\t\t\t\t      &iommu_dma_type);\n"
                "\tif (!ret && !strcmp(\"fastmap\", iommu_dma_type) &&\n"
                "\t    pci_priv->iommu_domain) { /* COS17_CNSS2_PCI_SMMU_NULL_FIX */\n"
                "\t\tcnss_pr_dbg(\"Enabling SMMU S1 stage\\n\");\n"
                "\t\tpci_priv->smmu_s1_enable = true;\n"
                "\t\tiommu_set_fault_handler(pci_priv->iommu_domain,\n"
                "\t\t\t\t\tcnss_pci_smmu_fault_handler, pci_priv);\n"
                "\t}\n",
            ),
        ],
    )
