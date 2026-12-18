"""Round 4 deep semantic kernel audit patches — Wave 3 (drivers/soc/qcom Part A & icnss2)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply verified Round 4 Wave 3 soc/qcom Part A & icnss2 fixes (43 compiled .o audited)."""
    # =========================================================================
    # 1. CDSP Resource Manager (drivers/soc/qcom/cdsprm.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/cdsprm.c",
        "/* COS17_R4_CDSPRM_FIX */",
        "cdsprm.c fix IS_ERR tcdev, VTCM negative/OOB bounds, rpmsg NULL/len, init unwind, stack init",
        [
            (
                "int cdsprm_compute_core_set_priority(unsigned int priority_idx)\n"
                "{\n"
                "\tstruct sysmon_msg_tx rpmsg_msg_tx;\n",
                "int cdsprm_compute_core_set_priority(unsigned int priority_idx)\n"
                "{\n"
                "\tstruct sysmon_msg_tx rpmsg_msg_tx = { 0 }; /* COS17_R4_CDSPRM_FIX */\n",
            ),
            (
                "\tint result = -EINVAL;\n"
                "\tstruct sysmon_msg_tx_v2 rpmsg_v2;\n"
                "\n"
                "\tif (gcdsprm.rpmsgdev && gcdsprm.cdsp_version > 1) {\n"
                "\t\trpmsg_v2.cdsp_ver_info = SYSMON_CDSP_GLINK_VERSION;\n"
                "\t\trpmsg_v2.feature_id = SYSMON_CDSP_FEATURE_VTCM_CONFIG;\n"
                "\t\trpmsg_v2.fs.vtcm_partition.command = VTCM_PARTITION_TEST;\n",
                "\tint result = -EINVAL;\n"
                "\tstruct sysmon_msg_tx_v2 rpmsg_v2 = { 0 };\n"
                "\n"
                "\tif (gcdsprm.rpmsgdev && gcdsprm.cdsp_version > 1) {\n"
                "\t\trpmsg_v2.cdsp_ver_info = SYSMON_CDSP_GLINK_VERSION;\n"
                "\t\trpmsg_v2.feature_id = SYSMON_CDSP_FEATURE_VTCM_CONFIG;\n"
                "\t\trpmsg_v2.fs.vtcm_partition.command = VTCM_PARTITION_TEST;\n",
            ),
            (
                "int cdsprm_compute_vtcm_set_partition_map(unsigned int b_vtcm_partitioning)\n"
                "{\n"
                "\tint i, j, result = -EINVAL;\n"
                "\tstruct sysmon_msg_tx_v2 rpmsg_v2;\n",
                "int cdsprm_compute_vtcm_set_partition_map(unsigned int b_vtcm_partitioning)\n"
                "{\n"
                "\tint i, j, result = -EINVAL;\n"
                "\tstruct sysmon_msg_tx_v2 rpmsg_v2 = { 0 };\n",
            ),
            (
                "int cdsprm_cxlimit_npu_activity_notify(unsigned int b_enabled)\n"
                "{\n"
                "\tint result = -EINVAL;\n"
                "\tstruct sysmon_msg_tx rpmsg_msg_tx;\n",
                "int cdsprm_cxlimit_npu_activity_notify(unsigned int b_enabled)\n"
                "{\n"
                "\tint result = -EINVAL;\n"
                "\tstruct sysmon_msg_tx rpmsg_msg_tx = { 0 };\n",
            ),
            (
                "\tenum cdsprm_npu_corner return_npu_corner = corner;\n"
                "\tstruct sysmon_msg_tx rpmsg_msg_tx;\n",
                "\tenum cdsprm_npu_corner return_npu_corner = corner;\n"
                "\tstruct sysmon_msg_tx rpmsg_msg_tx = { 0 };\n",
            ),
            (
                "int cdsprm_cxlimit_camera_activity_notify(unsigned int b_enabled)\n"
                "{\n"
                "\tstruct sysmon_msg_tx rpmsg_msg_tx;\n",
                "int cdsprm_cxlimit_camera_activity_notify(unsigned int b_enabled)\n"
                "{\n"
                "\tstruct sysmon_msg_tx rpmsg_msg_tx = { 0 };\n",
            ),
            (
                "static int cdsprm_thermal_cdsp_clk_limit(unsigned int level)\n"
                "{\n"
                "\tint result = -EINVAL;\n"
                "\tstruct sysmon_msg_tx rpmsg_msg_tx;\n",
                "static int cdsprm_thermal_cdsp_clk_limit(unsigned int level)\n"
                "{\n"
                "\tint result = -EINVAL;\n"
                "\tstruct sysmon_msg_tx rpmsg_msg_tx = { 0 };\n",
            ),
            (
                "static int cdsprm_thermal_hvx_instruction_limit(unsigned int level)\n"
                "{\n"
                "\tint result = -EINVAL;\n"
                "\tstruct sysmon_msg_tx rpmsg_msg_tx;\n",
                "static int cdsprm_thermal_hvx_instruction_limit(unsigned int level)\n"
                "{\n"
                "\tint result = -EINVAL;\n"
                "\tstruct sysmon_msg_tx rpmsg_msg_tx = { 0 };\n",
            ),
            (
                "static void cdsprm_rpmsg_send_details(void)\n"
                "{\n"
                "\tstruct sysmon_msg_tx rpmsg_msg_tx;\n"
                "\n"
                "\tif (!gcdsprm.cdsp_version)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (gcdsprm.cdsp_version > 1 && gcdsprm.b_vtcm_partition_en) {\n"
                "\t\tcdsprm_compute_vtcm_set_partition_map(VTCM_PARTITION_SET);\n"
                "\t}\n"
                "\n"
                "\tif (gcdsprm.b_cx_limit_en) {\n"
                "\t\treinit_completion(&gcdsprm.npu_activity_complete);\n"
                "\t\treinit_completion(&gcdsprm.npu_corner_complete);\n"
                "\n"
                "\t\tif (gcdsprm.npu_corner) {\n"
                "\t\t\trpmsg_msg_tx.feature_id =\n"
                "\t\t\t\tSYSMON_CDSP_FEATURE_NPU_CORNER_TX;\n"
                "\t\t\trpmsg_msg_tx.fs.npu_corner.corner =\n"
                "\t\t\t\t(unsigned int)gcdsprm.npu_corner;\n"
                "\t\t\trpmsg_msg_tx.size = sizeof(rpmsg_msg_tx);\n"
                "\t\t\trpmsg_send(gcdsprm.rpmsgdev->ept,\n"
                "\t\t\t\t\t&rpmsg_msg_tx,\n"
                "\t\t\t\t\tsizeof(rpmsg_msg_tx));\n"
                "\t\t}\n"
                "\n"
                "\t\tif (gcdsprm.b_npu_enabled) {\n"
                "\t\t\trpmsg_msg_tx.feature_id =\n"
                "\t\t\t\tSYSMON_CDSP_FEATURE_NPU_ACTIVITY_TX;\n"
                "\t\t\trpmsg_msg_tx.fs.npu_activity.b_enabled =\n"
                "\t\t\t\tgcdsprm.b_npu_enabled;\n"
                "\t\t\trpmsg_msg_tx.size = sizeof(rpmsg_msg_tx);\n"
                "\t\t\trpmsg_send(gcdsprm.rpmsgdev->ept,\n"
                "\t\t\t\t&rpmsg_msg_tx,\n"
                "\t\t\t\tsizeof(rpmsg_msg_tx));\n"
                "\t\t}\n"
                "\n"
                "\t\tcdsprm_compute_core_set_priority(gcdsprm.compute_prio_idx);\n"
                "\n"
                "\t\tif (gcdsprm.b_camera_enabled) {\n"
                "\t\t\trpmsg_msg_tx.feature_id =\n"
                "\t\t\t\tSYSMON_CDSP_FEATURE_CAMERA_ACTIVITY_TX;\n"
                "\t\t\trpmsg_msg_tx.fs.camera.b_enabled =\n"
                "\t\t\t\t\tgcdsprm.b_camera_enabled;\n"
                "\t\t\trpmsg_msg_tx.size = sizeof(rpmsg_msg_tx);\n"
                "\t\t\trpmsg_send(gcdsprm.rpmsgdev->ept,\n"
                "\t\t\t\t&rpmsg_msg_tx,\n"
                "\t\t\t\tsizeof(rpmsg_msg_tx));\n"
                "\t\t}\n"
                "\t}\n",
                "static void cdsprm_rpmsg_send_details(void)\n"
                "{\n"
                "\tstruct sysmon_msg_tx rpmsg_msg_tx = { 0 };\n"
                "\tstruct rpmsg_device *rpdev = READ_ONCE(gcdsprm.rpmsgdev);\n"
                "\n"
                "\tif (!gcdsprm.cdsp_version || !rpdev)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (gcdsprm.cdsp_version > 1 && gcdsprm.b_vtcm_partition_en) {\n"
                "\t\tcdsprm_compute_vtcm_set_partition_map(VTCM_PARTITION_SET);\n"
                "\t}\n"
                "\n"
                "\tif (gcdsprm.b_cx_limit_en) {\n"
                "\t\treinit_completion(&gcdsprm.npu_activity_complete);\n"
                "\t\treinit_completion(&gcdsprm.npu_corner_complete);\n"
                "\n"
                "\t\tif (gcdsprm.npu_corner) {\n"
                "\t\t\trpmsg_msg_tx.feature_id =\n"
                "\t\t\t\tSYSMON_CDSP_FEATURE_NPU_CORNER_TX;\n"
                "\t\t\trpmsg_msg_tx.fs.npu_corner.corner =\n"
                "\t\t\t\t(unsigned int)gcdsprm.npu_corner;\n"
                "\t\t\trpmsg_msg_tx.size = sizeof(rpmsg_msg_tx);\n"
                "\t\t\trpmsg_send(rpdev->ept,\n"
                "\t\t\t\t\t&rpmsg_msg_tx,\n"
                "\t\t\t\t\tsizeof(rpmsg_msg_tx));\n"
                "\t\t}\n"
                "\n"
                "\t\tif (gcdsprm.b_npu_enabled) {\n"
                "\t\t\trpmsg_msg_tx.feature_id =\n"
                "\t\t\t\tSYSMON_CDSP_FEATURE_NPU_ACTIVITY_TX;\n"
                "\t\t\trpmsg_msg_tx.fs.npu_activity.b_enabled =\n"
                "\t\t\t\tgcdsprm.b_npu_enabled;\n"
                "\t\t\trpmsg_msg_tx.size = sizeof(rpmsg_msg_tx);\n"
                "\t\t\trpmsg_send(rpdev->ept,\n"
                "\t\t\t\t&rpmsg_msg_tx,\n"
                "\t\t\t\tsizeof(rpmsg_msg_tx));\n"
                "\t\t}\n"
                "\n"
                "\t\tcdsprm_compute_core_set_priority(gcdsprm.compute_prio_idx);\n"
                "\n"
                "\t\tif (gcdsprm.b_camera_enabled) {\n"
                "\t\t\trpmsg_msg_tx.feature_id =\n"
                "\t\t\t\tSYSMON_CDSP_FEATURE_CAMERA_ACTIVITY_TX;\n"
                "\t\t\trpmsg_msg_tx.fs.camera.b_enabled =\n"
                "\t\t\t\t\tgcdsprm.b_camera_enabled;\n"
                "\t\t\trpmsg_msg_tx.size = sizeof(rpmsg_msg_tx);\n"
                "\t\t\trpmsg_send(rpdev->ept,\n"
                "\t\t\t\t&rpmsg_msg_tx,\n"
                "\t\t\t\tsizeof(rpmsg_msg_tx));\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tint result = 0;\n"
                "\tstruct sysmon_msg_tx rpmsg_msg_tx;\n"
                "\n"
                "\twhile (!kthread_should_stop()) {\n",
                "\tint result = 0;\n"
                "\tstruct sysmon_msg_tx rpmsg_msg_tx = { 0 };\n"
                "\n"
                "\twhile (!kthread_should_stop()) {\n",
            ),
            (
                "\t\t\trpmsg_msg_tx.size = sizeof(rpmsg_msg_tx);\n"
                "\t\t\tresult = rpmsg_send(gcdsprm.rpmsgdev->ept,\n"
                "\t\t\t\t&rpmsg_msg_tx,\n"
                "\t\t\t\tsizeof(rpmsg_msg_tx));\n",
                "\t\t\trpmsg_msg_tx.size = sizeof(rpmsg_msg_tx);\n"
                "\t\t\t{\n"
                "\t\t\t\tstruct rpmsg_device *rpdev =\n"
                "\t\t\t\t\tREAD_ONCE(gcdsprm.rpmsgdev);\n"
                "\n"
                "\t\t\t\tresult = rpdev ? rpmsg_send(rpdev->ept,\n"
                "\t\t\t\t\t&rpmsg_msg_tx,\n"
                "\t\t\t\t\tsizeof(rpmsg_msg_tx)) : -ENODEV;\n"
                "\t\t\t}\n",
            ),
            (
                "\tif (!data || (len < sizeof(*msg))) {\n",
                "\tif (!data || (len < (int)sizeof(*msg))) {\n",
            ),
            (
                "\t\tif (IS_ERR(tcdev)) {\n"
                "\t\t\tdev_err(dev,\n"
                "\t\t\t\t\"CDSP thermal driver reg failed\\n\");\n"
                "\t\t}\n"
                "\n"
                "\t\tgcdsprm.cdsp_tcdev = tcdev;\n"
                "\t\tthermal_cdev_update(tcdev);\n",
                "\t\tif (IS_ERR(tcdev)) {\n"
                "\t\t\tdev_err(dev,\n"
                "\t\t\t\t\"CDSP thermal driver reg failed\\n\");\n"
                "\t\t} else {\n"
                "\t\t\tgcdsprm.cdsp_tcdev = tcdev;\n"
                "\t\t\tthermal_cdev_update(tcdev);\n"
                "\t\t}\n",
            ),
            (
                "\t\tn = of_property_count_u32_elems(dev->of_node,\n"
                "\t\t\t\"qcom,vtcm-partition-info\");\n"
                "\n"
                "\t\tgcdsprm.vtcm_partition.num_partitions = (n / 3);\n"
                "\n"
                "\t\tif ((n % 3) != 0) {\n"
                "\t\t\tdev_err(dev,\n"
                "\t\t\t\"Maps are expected to have %d elements each entry\\n\",\n"
                "\t\t\t n/3);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n",
                "\t\tn = of_property_count_u32_elems(dev->of_node,\n"
                "\t\t\t\"qcom,vtcm-partition-info\");\n"
                "\t\tif (n < 0 || (n % 3) != 0 ||\n"
                "\t\t    (n / 3) > NUM_VTCM_PARTITIONS_MAX) {\n"
                "\t\t\tdev_err(dev,\n"
                "\t\t\t\"Invalid VTCM partition info count %d\\n\", n);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tgcdsprm.vtcm_partition.num_partitions = (n / 3);\n",
            ),
            (
                "\t\tm = of_property_count_u32_elems(dev->of_node,\n"
                "\t\t\t\"qcom,vtcm-partition-map\");\n"
                "\n"
                "\t\tgcdsprm.vtcm_partition.num_app_id_maps = (m / 2);\n"
                "\n"
                "\t\tif ((m % 2) != 0) {\n"
                "\t\t\tdev_err(dev,\n"
                "\t\t\t\"Maps to have %d elements each entry\\n\", m / 2);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n",
                "\t\tm = of_property_count_u32_elems(dev->of_node,\n"
                "\t\t\t\"qcom,vtcm-partition-map\");\n"
                "\t\tif (m < 0 || (m % 2) != 0 ||\n"
                "\t\t    (m / 2) > NUM_VTCM_APPID_MAPS_MAX) {\n"
                "\t\t\tdev_err(dev,\n"
                "\t\t\t\"Invalid VTCM partition map count %d\\n\", m);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tgcdsprm.vtcm_partition.num_app_id_maps = (m / 2);\n",
            ),
            (
                "\t\tif (IS_ERR(tcdev)) {\n"
                "\t\t\tdev_err(dev,\n"
                "\t\t\t\t\"HVX thermal driver reg failed\\n\");\n"
                "\t\t}\n"
                "\t\tgcdsprm.hvx_tcdev = tcdev;\n"
                "\t\tthermal_cdev_update(tcdev);\n",
                "\t\tif (IS_ERR(tcdev)) {\n"
                "\t\t\tdev_err(dev,\n"
                "\t\t\t\t\"HVX thermal driver reg failed\\n\");\n"
                "\t\t} else {\n"
                "\t\t\tgcdsprm.hvx_tcdev = tcdev;\n"
                "\t\t\tthermal_cdev_update(tcdev);\n"
                "\t\t}\n",
            ),
            (
                "bail:\n"
                "\tdestroy_workqueue(gcdsprm.delay_work_queue);\n"
                "err_wq:\n"
                "\tkthread_stop(gcdsprm.cdsprm_wq_task);\n"
                "\n"
                "\treturn err;\n"
                "}\n"
                "\n"
                "static void __exit cdsprm_exit(void)\n"
                "{\n"
                "\tstruct sysmon_msg_tx rpmsg_msg_tx;\n",
                "bail:\n"
                "\tif (gcdsprm.b_hvxrm_devinit) {\n"
                "\t\tplatform_driver_unregister(&hvx_rm);\n"
                "\t\tgcdsprm.b_hvxrm_devinit = false;\n"
                "\t}\n"
                "\tif (gcdsprm.b_cdsprm_devinit) {\n"
                "\t\tplatform_driver_unregister(&cdsp_rm);\n"
                "\t\tgcdsprm.b_cdsprm_devinit = false;\n"
                "\t}\n"
                "\tkthread_stop(gcdsprm.cdsprm_wq_task);\n"
                "\tdestroy_workqueue(gcdsprm.delay_work_queue);\n"
                "\treturn err;\n"
                "err_wq:\n"
                "\tkthread_stop(gcdsprm.cdsprm_wq_task);\n"
                "\n"
                "\treturn err;\n"
                "}\n"
                "\n"
                "static void __exit cdsprm_exit(void)\n"
                "{\n"
                "\tstruct sysmon_msg_tx rpmsg_msg_tx = { 0 };\n",
            ),
            (
                "\tif (gcdsprm.cdsp_version && gcdsprm.b_cx_limit_en) {\n"
                "\n"
                "\t\tif (gcdsprm.b_npu_enabled) {\n"
                "\t\t\trpmsg_msg_tx.feature_id =\n"
                "\t\t\t\tSYSMON_CDSP_FEATURE_NPU_ACTIVITY_TX;\n"
                "\t\t\trpmsg_msg_tx.fs.npu_activity.b_enabled = 0;\n"
                "\t\t\trpmsg_msg_tx.size = sizeof(rpmsg_msg_tx);\n"
                "\t\t\trpmsg_send(gcdsprm.rpmsgdev->ept,\n"
                "\t\t\t\t&rpmsg_msg_tx,\n"
                "\t\t\t\tsizeof(rpmsg_msg_tx));\n"
                "\t\t\tgcdsprm.b_npu_enabled = 0;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (gcdsprm.npu_corner) {\n"
                "\t\t\trpmsg_msg_tx.feature_id =\n"
                "\t\t\t\tSYSMON_CDSP_FEATURE_NPU_CORNER_TX;\n"
                "\t\t\trpmsg_msg_tx.fs.npu_corner.corner = 0;\n"
                "\t\t\trpmsg_msg_tx.size = sizeof(rpmsg_msg_tx);\n"
                "\t\t\trpmsg_send(gcdsprm.rpmsgdev->ept,\n"
                "\t\t\t\t\t&rpmsg_msg_tx,\n"
                "\t\t\t\t\tsizeof(rpmsg_msg_tx));\n"
                "\t\t\tgcdsprm.npu_corner = 0;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (gcdsprm.b_camera_enabled) {\n"
                "\t\t\trpmsg_msg_tx.feature_id =\n"
                "\t\t\t\tSYSMON_CDSP_FEATURE_CAMERA_ACTIVITY_TX;\n"
                "\t\t\trpmsg_msg_tx.fs.camera.b_enabled = 0;\n"
                "\t\t\trpmsg_msg_tx.size = sizeof(rpmsg_msg_tx);\n"
                "\t\t\trpmsg_send(gcdsprm.rpmsgdev->ept,\n"
                "\t\t\t\t&rpmsg_msg_tx,\n"
                "\t\t\t\tsizeof(rpmsg_msg_tx));\n"
                "\t\t\tgcdsprm.b_camera_enabled = 0;\n"
                "\t\t}\n"
                "\t}\n",
                "\tif (gcdsprm.cdsp_version && gcdsprm.b_cx_limit_en) {\n"
                "\t\tstruct rpmsg_device *rpdev = READ_ONCE(gcdsprm.rpmsgdev);\n"
                "\n"
                "\t\tif (rpdev && gcdsprm.b_npu_enabled) {\n"
                "\t\t\trpmsg_msg_tx.feature_id =\n"
                "\t\t\t\tSYSMON_CDSP_FEATURE_NPU_ACTIVITY_TX;\n"
                "\t\t\trpmsg_msg_tx.fs.npu_activity.b_enabled = 0;\n"
                "\t\t\trpmsg_msg_tx.size = sizeof(rpmsg_msg_tx);\n"
                "\t\t\trpmsg_send(rpdev->ept,\n"
                "\t\t\t\t&rpmsg_msg_tx,\n"
                "\t\t\t\tsizeof(rpmsg_msg_tx));\n"
                "\t\t\tgcdsprm.b_npu_enabled = 0;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (rpdev && gcdsprm.npu_corner) {\n"
                "\t\t\trpmsg_msg_tx.feature_id =\n"
                "\t\t\t\tSYSMON_CDSP_FEATURE_NPU_CORNER_TX;\n"
                "\t\t\trpmsg_msg_tx.fs.npu_corner.corner = 0;\n"
                "\t\t\trpmsg_msg_tx.size = sizeof(rpmsg_msg_tx);\n"
                "\t\t\trpmsg_send(rpdev->ept,\n"
                "\t\t\t\t\t&rpmsg_msg_tx,\n"
                "\t\t\t\t\tsizeof(rpmsg_msg_tx));\n"
                "\t\t\tgcdsprm.npu_corner = 0;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (rpdev && gcdsprm.b_camera_enabled) {\n"
                "\t\t\trpmsg_msg_tx.feature_id =\n"
                "\t\t\t\tSYSMON_CDSP_FEATURE_CAMERA_ACTIVITY_TX;\n"
                "\t\t\trpmsg_msg_tx.fs.camera.b_enabled = 0;\n"
                "\t\t\trpmsg_msg_tx.size = sizeof(rpmsg_msg_tx);\n"
                "\t\t\trpmsg_send(rpdev->ept,\n"
                "\t\t\t\t&rpmsg_msg_tx,\n"
                "\t\t\t\tsizeof(rpmsg_msg_tx));\n"
                "\t\t\tgcdsprm.b_camera_enabled = 0;\n"
                "\t\t}\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 2. Command DB (drivers/soc/qcom/cmd-db.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/cmd-db.c",
        "/* COS17_R4_CMD_DB_FIX */",
        "cmd-db.c fix NULL deref before cmd_db_ready check and memunmap leak on bad magic",
        [
            (
                "bool cmd_db_is_standalone(void)\n"
                "{\n"
                "\tint ret = cmd_db_ready();\n"
                "\tu32 standalone = le32_to_cpu(cmd_db_header->reserved) &\n"
                "\t\t\t CMD_DB_STANDALONE_MASK;\n"
                "\n"
                "\treturn !ret && standalone;\n"
                "}\n",
                "bool cmd_db_is_standalone(void)\n"
                "{\n"
                "\tint ret = cmd_db_ready(); /* COS17_R4_CMD_DB_FIX */\n"
                "\tu32 standalone;\n"
                "\n"
                "\tif (ret)\n"
                "\t\treturn false;\n"
                "\tstandalone = le32_to_cpu(cmd_db_header->reserved) &\n"
                "\t\t     CMD_DB_STANDALONE_MASK;\n"
                "\n"
                "\treturn standalone != 0;\n"
                "}\n",
            ),
            (
                "\tif (!cmd_db_magic_matches(cmd_db_header)) {\n"
                "\t\tdev_err(&pdev->dev, \"Invalid Command DB Magic\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!cmd_db_magic_matches(cmd_db_header)) {\n"
                "\t\tdev_err(&pdev->dev, \"Invalid Command DB Magic\\n\");\n"
                "\t\tmemunmap(cmd_db_header);\n"
                "\t\tcmd_db_header = NULL;\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 3. ICNSS2 WCN6750 Platform Driver (drivers/soc/qcom/icnss2/)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/icnss2/debug.c",
        "/* COS17_R4_ICNSS_DEBUG_FIX */",
        "icnss2/debug.c fix NULL batt_psy deref and missing single_release on seq_file fops",
        [
            (
                "static const struct file_operations icnss_regwrite_fops = {\n"
                "\t.read\t\t= seq_read,\n"
                "\t.write          = icnss_regwrite_write,\n"
                "\t.open           = icnss_regwrite_open,\n"
                "\t.owner          = THIS_MODULE,\n"
                "\t.llseek\t\t= seq_lseek,\n"
                "};\n",
                "static const struct file_operations icnss_regwrite_fops = { /* COS17_R4_ICNSS_DEBUG_FIX */\n"
                "\t.read\t\t= seq_read,\n"
                "\t.write          = icnss_regwrite_write,\n"
                "\t.open           = icnss_regwrite_open,\n"
                "\t.release        = single_release,\n"
                "\t.owner          = THIS_MODULE,\n"
                "\t.llseek\t\t= seq_lseek,\n"
                "};\n",
            ),
            (
                "static const struct file_operations icnss_regread_fops = {\n"
                "\t.read           = seq_read,\n"
                "\t.write          = icnss_regread_write,\n"
                "\t.open           = icnss_regread_open,\n"
                "\t.owner          = THIS_MODULE,\n"
                "\t.llseek         = seq_lseek,\n"
                "};\n",
                "static const struct file_operations icnss_regread_fops = {\n"
                "\t.read           = seq_read,\n"
                "\t.write          = icnss_regread_write,\n"
                "\t.open           = icnss_regread_open,\n"
                "\t.release        = single_release,\n"
                "\t.owner          = THIS_MODULE,\n"
                "\t.llseek         = seq_lseek,\n"
                "};\n",
            ),
            (
                "\t\tcase 6:\n"
                "\t\t\tpower_supply_changed(priv->batt_psy);\n"
                "\t\t\tbreak;\n",
                "\t\tcase 6:\n"
                "\t\t\tif (priv->batt_psy)\n"
                "\t\t\t\tpower_supply_changed(priv->batt_psy);\n"
                "\t\t\tbreak;\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/icnss2/main.c",
        "/* COS17_R4_ICNSS_MAIN_FIX */",
        "icnss2/main.c fix IS_ERR/NULL derefs, PSF teardown UAF, tcdev race, m3/qdss leaks, MSI OOB",
        [
            (
                "static ssize_t icnss_sysfs_store(struct kobject *kobj,\n"
                "\t\t\t\t struct kobj_attribute *attr,\n"
                "\t\t\t\t const char *buf, size_t count)\n"
                "{\n"
                "\tstruct icnss_priv *priv = icnss_get_plat_priv();\n"
                "\n"
                "\tatomic_set(&priv->is_shutdown, true);\n",
                "static ssize_t icnss_sysfs_store(struct kobject *kobj,\n"
                "\t\t\t\t struct kobj_attribute *attr,\n"
                "\t\t\t\t const char *buf, size_t count)\n"
                "{\n"
                "\tstruct icnss_priv *priv = icnss_get_plat_priv(); /* COS17_R4_ICNSS_MAIN_FIX */\n"
                "\n"
                "\tif (!priv)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tatomic_set(&priv->is_shutdown, true);\n",
            ),
            (
                "\t\tpriv->mem_base_va = devm_ioremap(&priv->pdev->dev,\n"
                "\t\t\t\t\t\t priv->mem_base_pa,\n"
                "\t\t\t\t\t\t priv->mem_base_size);\n"
                "\t\tif (!priv->mem_base_va) {\n"
                "\t\t\ticnss_pr_err(\"Ioremap failed for bar address\\n\");\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto device_info_failure;\n"
                "\t\t}\n"
                "\n"
                "\t\ticnss_pr_dbg(\"Non-Secured Bar Address pa: %pa, va: 0x%pK\\n\",\n"
                "\t\t\t     &priv->mem_base_pa,\n"
                "\t\t\t     priv->mem_base_va);\n"
                "\n"
                "\t\tif (priv->mhi_state_info_pa)\n"
                "\t\t\tpriv->mhi_state_info_va = devm_ioremap(&priv->pdev->dev,\n"
                "\t\t\t\t\t\tpriv->mhi_state_info_pa,\n"
                "\t\t\t\t\t\tPAGE_SIZE);\n",
                "\t\tif (priv->mem_base_va) {\n"
                "\t\t\tdevm_iounmap(&priv->pdev->dev, priv->mem_base_va);\n"
                "\t\t\tpriv->mem_base_va = NULL;\n"
                "\t\t}\n"
                "\t\tpriv->mem_base_va = devm_ioremap(&priv->pdev->dev,\n"
                "\t\t\t\t\t\t priv->mem_base_pa,\n"
                "\t\t\t\t\t\t priv->mem_base_size);\n"
                "\t\tif (!priv->mem_base_va) {\n"
                "\t\t\ticnss_pr_err(\"Ioremap failed for bar address\\n\");\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto device_info_failure;\n"
                "\t\t}\n"
                "\n"
                "\t\ticnss_pr_dbg(\"Non-Secured Bar Address pa: %pa, va: 0x%pK\\n\",\n"
                "\t\t\t     &priv->mem_base_pa,\n"
                "\t\t\t     priv->mem_base_va);\n"
                "\n"
                "\t\tif (priv->mhi_state_info_pa) {\n"
                "\t\t\tif (priv->mhi_state_info_va) {\n"
                "\t\t\t\tdevm_iounmap(&priv->pdev->dev,\n"
                "\t\t\t\t\t     priv->mhi_state_info_va);\n"
                "\t\t\t\tpriv->mhi_state_info_va = NULL;\n"
                "\t\t\t}\n"
                "\t\t\tpriv->mhi_state_info_va = devm_ioremap(&priv->pdev->dev,\n"
                "\t\t\t\t\t\tpriv->mhi_state_info_pa,\n"
                "\t\t\t\t\t\tPAGE_SIZE);\n"
                "\t\t}\n",
            ),
            (
                "\tif (!priv->qdss_mem_seg_len) {\n"
                "\t\ticnss_pr_err(\"Memory for QDSS trace is not available\\n\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
                "\tif (!priv->qdss_mem_seg_len) {\n"
                "\t\ticnss_pr_err(\"Memory for QDSS trace is not available\\n\");\n"
                "\t\tkfree(data);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
            ),
            (
                "\t\tif (qcom_smem_state_update_bits(\n"
                "\t\t\t\tpriv->smp2p_info.smem_state,\n"
                "\t\t\t\tICNSS_SMEM_VALUE_MASK,\n"
                "\t\t\t\t0))\n"
                "\t\t\ticnss_pr_dbg(\"Error in SMP2P sent ret: %d\\n\");\n",
                "\t\t{\n"
                "\t\t\tint smp2p_ret = qcom_smem_state_update_bits(\n"
                "\t\t\t\tpriv->smp2p_info.smem_state,\n"
                "\t\t\t\tICNSS_SMEM_VALUE_MASK,\n"
                "\t\t\t\t0);\n"
                "\t\t\tif (smp2p_ret)\n"
                "\t\t\t\ticnss_pr_dbg(\"Error in SMP2P sent ret: %d\\n\", smp2p_ret);\n"
                "\t\t}\n",
            ),
            (
                "\tfor (i = 0; i < event_data->no_of_valid_segments; i++) {\n"
                "\t\tmemset(&segment, 0, sizeof(segment));\n"
                "\t\tsegment.v_address = devm_ioremap(&priv->pdev->dev,\n"
                "\t\t\t\t\t\tevent_data->m3_segment[i].addr,\n"
                "\t\t\t\t\t\tevent_data->m3_segment[i].size);\n"
                "\t\tif (!segment.v_address) {\n"
                "\t\t\ticnss_pr_err(\"Failed to ioremap M3 Dump region\");\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto send_resp;\n"
                "\t\t}\n"
                "\n"
                "\t\tsegment.size = event_data->m3_segment[i].size;\n"
                "\t\tsegment.name = event_data->m3_segment[i].name;\n"
                "\n"
                "\t\tswitch (event_data->m3_segment[i].type) {\n"
                "\t\tcase QMI_M3_SEGMENT_PHYAREG_V01:\n"
                "\t\t\tret = do_ramdump(priv->m3_dump_dev_seg1, &segment, 1);\n"
                "\t\t\tbreak;\n"
                "\t\tcase QMI_M3_SEGMENT_PHYDBG_V01:\n"
                "\t\t\tret = do_ramdump(priv->m3_dump_dev_seg2, &segment, 1);\n"
                "\t\t\tbreak;\n"
                "\t\tcase QMI_M3_SEGMENT_WMAC0_REG_V01:\n"
                "\t\t\tret = do_ramdump(priv->m3_dump_dev_seg3, &segment, 1);\n"
                "\t\t\tbreak;\n"
                "\t\tcase QMI_M3_SEGMENT_WCSSDBG_V01:\n"
                "\t\t\tret = do_ramdump(priv->m3_dump_dev_seg4, &segment, 1);\n"
                "\t\t\tbreak;\n"
                "\t\tcase QMI_M3_SEGMENT_PHYAPDMEM_V01:\n"
                "\t\t\tret = do_ramdump(priv->m3_dump_dev_seg5, &segment, 1);\n"
                "\t\t\tbreak;\n"
                "\t\tdefault:\n"
                "\t\t\ticnss_pr_err(\"Invalid Segment type: %d\",\n"
                "\t\t\t\t     event_data->m3_segment[i].type);\n"
                "\t\t}\n"
                "\n"
                "\t\tif (ret) {\n"
                "\t\t\tstatus = ret;\n"
                "\t\t\ticnss_pr_err(\"Failed to dump m3 %s segment, err = %d\\n\",\n"
                "\t\t\t\t     event_data->m3_segment[i].name, ret);\n"
                "\t\t}\n"
                "\t}\n"
                "send_resp:\n"
                "\ticnss_wlfw_m3_dump_upload_done_send_sync(priv, event_data->pdev_id,\n"
                "\t\t\t\t\t\t status);\n"
                "\n"
                "\treturn ret;\n",
                "\tfor (i = 0; i < event_data->no_of_valid_segments; i++) {\n"
                "\t\tmemset(&segment, 0, sizeof(segment));\n"
                "\t\tsegment.v_address = ioremap(event_data->m3_segment[i].addr,\n"
                "\t\t\t\t\t    event_data->m3_segment[i].size);\n"
                "\t\tif (!segment.v_address) {\n"
                "\t\t\ticnss_pr_err(\"Failed to ioremap M3 Dump region\");\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto send_resp;\n"
                "\t\t}\n"
                "\n"
                "\t\tsegment.size = event_data->m3_segment[i].size;\n"
                "\t\tsegment.name = event_data->m3_segment[i].name;\n"
                "\n"
                "\t\tswitch (event_data->m3_segment[i].type) {\n"
                "\t\tcase QMI_M3_SEGMENT_PHYAREG_V01:\n"
                "\t\t\tret = do_ramdump(priv->m3_dump_dev_seg1, &segment, 1);\n"
                "\t\t\tbreak;\n"
                "\t\tcase QMI_M3_SEGMENT_PHYDBG_V01:\n"
                "\t\t\tret = do_ramdump(priv->m3_dump_dev_seg2, &segment, 1);\n"
                "\t\t\tbreak;\n"
                "\t\tcase QMI_M3_SEGMENT_WMAC0_REG_V01:\n"
                "\t\t\tret = do_ramdump(priv->m3_dump_dev_seg3, &segment, 1);\n"
                "\t\t\tbreak;\n"
                "\t\tcase QMI_M3_SEGMENT_WCSSDBG_V01:\n"
                "\t\t\tret = do_ramdump(priv->m3_dump_dev_seg4, &segment, 1);\n"
                "\t\t\tbreak;\n"
                "\t\tcase QMI_M3_SEGMENT_PHYAPDMEM_V01:\n"
                "\t\t\tret = do_ramdump(priv->m3_dump_dev_seg5, &segment, 1);\n"
                "\t\t\tbreak;\n"
                "\t\tdefault:\n"
                "\t\t\ticnss_pr_err(\"Invalid Segment type: %d\",\n"
                "\t\t\t\t     event_data->m3_segment[i].type);\n"
                "\t\t}\n"
                "\n"
                "\t\tiounmap(segment.v_address);\n"
                "\t\tif (ret) {\n"
                "\t\t\tstatus = ret;\n"
                "\t\t\ticnss_pr_err(\"Failed to dump m3 %s segment, err = %d\\n\",\n"
                "\t\t\t\t     event_data->m3_segment[i].name, ret);\n"
                "\t\t}\n"
                "\t}\n"
                "send_resp:\n"
                "\ticnss_wlfw_m3_dump_upload_done_send_sync(priv, event_data->pdev_id,\n"
                "\t\t\t\t\t\t status);\n"
                "\tkfree(event_data);\n"
                "\n"
                "\treturn ret;\n",
            ),
            (
                "\tif (IS_ERR(priv->wpss_notify_handler)) {\n"
                "\t\tret = PTR_ERR(priv->wpss_notify_handler);\n"
                "\t\ticnss_pr_err(\"WPSS register notifier failed: %d\\n\", ret);\n"
                "\t}\n"
                "\n"
                "\tset_bit(ICNSS_SSR_REGISTERED, &priv->state);\n"
                "\n"
                "\treturn ret;\n",
                "\tif (IS_ERR(priv->wpss_notify_handler)) {\n"
                "\t\tret = PTR_ERR(priv->wpss_notify_handler);\n"
                "\t\tpriv->wpss_notify_handler = NULL;\n"
                "\t\ticnss_pr_err(\"WPSS register notifier failed: %d\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tset_bit(ICNSS_SSR_REGISTERED, &priv->state);\n"
                "\n"
                "\treturn ret;\n",
            ),
            (
                "\tif (IS_ERR(priv->modem_notify_handler)) {\n"
                "\t\tret = PTR_ERR(priv->modem_notify_handler);\n"
                "\t\ticnss_pr_err(\"Modem register notifier failed: %d\\n\", ret);\n"
                "\t}\n"
                "\n"
                "\tset_bit(ICNSS_SSR_REGISTERED, &priv->state);\n"
                "\n"
                "\treturn ret;\n",
                "\tif (IS_ERR(priv->modem_notify_handler)) {\n"
                "\t\tret = PTR_ERR(priv->modem_notify_handler);\n"
                "\t\tpriv->modem_notify_handler = NULL;\n"
                "\t\ticnss_pr_err(\"Modem register notifier failed: %d\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tset_bit(ICNSS_SSR_REGISTERED, &priv->state);\n"
                "\n"
                "\treturn ret;\n",
            ),
            (
                "free_handle:\n"
                "\tfor (i = 0; i < pd->total_domains; i++) {\n"
                "\t\tif (notifier[i].handle)\n"
                "\t\t\tservice_notif_unregister_notifier(notifier[i].handle,\n"
                "\t\t\t\t\t&priv->service_notifier_nb);\n"
                "\t}\n",
                "free_handle:\n"
                "\tfor (i = 0; i < pd->total_domains; i++) {\n"
                "\t\tif (!IS_ERR_OR_NULL(notifier[i].handle))\n"
                "\t\t\tservice_notif_unregister_notifier(notifier[i].handle,\n"
                "\t\t\t\t\t&priv->service_notifier_nb);\n"
                "\t}\n",
            ),
            (
                "static int icnss_tcdev_set_cur_state(struct thermal_cooling_device *tcdev,\n"
                "\t\t\t\t\tunsigned long thermal_state)\n"
                "{\n"
                "\tstruct icnss_thermal_cdev *icnss_tcdev = tcdev->devdata;\n"
                "\tstruct device *dev = &penv->pdev->dev;\n"
                "\tint ret = 0;\n"
                "\n"
                "\n"
                "\tif (!penv->ops || !penv->ops->set_therm_cdev_state)\n"
                "\t\treturn 0;\n",
                "static int icnss_tcdev_set_cur_state(struct thermal_cooling_device *tcdev,\n"
                "\t\t\t\t\tunsigned long thermal_state)\n"
                "{\n"
                "\tstruct icnss_thermal_cdev *icnss_tcdev = tcdev->devdata;\n"
                "\tstruct device *dev;\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (!penv || !penv->pdev || !penv->ops ||\n"
                "\t    !penv->ops->set_therm_cdev_state)\n"
                "\t\treturn 0;\n"
                "\tdev = &penv->pdev->dev;\n",
            ),
            (
                "\t\ticnss_pr_dbg(\"Cooling device registered for cdev id %d\",\n"
                "\t\t\t     icnss_tcdev->tcdev_id);\n"
                "\t\tlist_add(&icnss_tcdev->tcdev_list,\n"
                "\t\t\t &priv->icnss_tcdev_list);\n",
                "\t\ticnss_pr_dbg(\"Cooling device registered for cdev id %d\",\n"
                "\t\t\t     icnss_tcdev->tcdev_id);\n"
                "\t\tmutex_lock(&priv->tcdev_lock);\n"
                "\t\tlist_add(&icnss_tcdev->tcdev_list,\n"
                "\t\t\t &priv->icnss_tcdev_list);\n"
                "\t\tmutex_unlock(&priv->tcdev_lock);\n",
            ),
            (
                "void icnss_thermal_cdev_unregister(struct device *dev, int tcdev_id)\n"
                "{\n"
                "\tstruct icnss_priv *priv = dev_get_drvdata(dev);\n"
                "\tstruct icnss_thermal_cdev *icnss_tcdev = NULL;\n"
                "\n"
                "\twhile (!list_empty(&priv->icnss_tcdev_list)) {\n"
                "\t\ticnss_tcdev = list_first_entry(&priv->icnss_tcdev_list,\n"
                "\t\t\t\t\t       struct icnss_thermal_cdev,\n"
                "\t\t\t\t\t       tcdev_list);\n"
                "\t\tthermal_cooling_device_unregister(icnss_tcdev->tcdev);\n"
                "\t\tlist_del(&icnss_tcdev->tcdev_list);\n"
                "\t\tkfree(icnss_tcdev);\n"
                "\t}\n"
                "}\n",
                "void icnss_thermal_cdev_unregister(struct device *dev, int tcdev_id)\n"
                "{\n"
                "\tstruct icnss_priv *priv = dev_get_drvdata(dev);\n"
                "\tstruct icnss_thermal_cdev *icnss_tcdev = NULL;\n"
                "\n"
                "\tif (!priv)\n"
                "\t\treturn;\n"
                "\tfor (;;) {\n"
                "\t\tmutex_lock(&priv->tcdev_lock);\n"
                "\t\tif (list_empty(&priv->icnss_tcdev_list)) {\n"
                "\t\t\tmutex_unlock(&priv->tcdev_lock);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\ticnss_tcdev = list_first_entry(&priv->icnss_tcdev_list,\n"
                "\t\t\t\t\t       struct icnss_thermal_cdev,\n"
                "\t\t\t\t\t       tcdev_list);\n"
                "\t\tlist_del(&icnss_tcdev->tcdev_list);\n"
                "\t\tmutex_unlock(&priv->tcdev_lock);\n"
                "\t\tthermal_cooling_device_unregister(icnss_tcdev->tcdev);\n"
                "\t\tkfree(icnss_tcdev);\n"
                "\t}\n"
                "}\n",
            ),
            (
                "\t\t*thermal_state = icnss_tcdev->curr_thermal_state;\n"
                "\t\tmutex_unlock(&priv->tcdev_lock);\n"
                "\t\ticnss_pr_dbg(\"Cooling device current state: %ld, for cdev id %d\",\n"
                "\t\t\t     icnss_tcdev->curr_thermal_state, tcdev_id);\n",
                "\t\t*thermal_state = icnss_tcdev->curr_thermal_state;\n"
                "\t\tmutex_unlock(&priv->tcdev_lock);\n"
                "\t\ticnss_pr_dbg(\"Cooling device current state: %ld, for cdev id %d\",\n"
                "\t\t\t     *thermal_state, tcdev_id);\n",
            ),
            (
                "int icnss_get_msi_irq(struct device *dev, unsigned int vector)\n"
                "{\n"
                "\tstruct icnss_priv *priv = dev_get_drvdata(dev);\n"
                "\tint irq_num;\n"
                "\n"
                "\tirq_num = priv->srng_irqs[vector];\n",
                "int icnss_get_msi_irq(struct device *dev, unsigned int vector)\n"
                "{\n"
                "\tstruct icnss_priv *priv = dev_get_drvdata(dev);\n"
                "\tint irq_num;\n"
                "\n"
                "\tif (!priv || vector >= IWCN_MAX_IRQ_REGISTRATIONS)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tirq_num = priv->srng_irqs[vector];\n",
            ),
            (
                "\tif (priv->magic != ICNSS_MAGIC) {\n"
                "\t\ticnss_pr_err(\"Invalid drvdata for diag read: dev %pK, data %pK, magic 0x%x\\n\",\n"
                "\t\t\t     dev, priv, priv->magic);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!priv || priv->magic != ICNSS_MAGIC) {\n"
                "\t\ticnss_pr_err(\"Invalid drvdata for diag read: dev %pK, data %pK\\n\",\n"
                "\t\t\t     dev, priv);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (priv->magic != ICNSS_MAGIC) {\n"
                "\t\ticnss_pr_err(\"Invalid drvdata for diag write: dev %pK, data %pK, magic 0x%x\\n\",\n"
                "\t\t\t     dev, priv, priv->magic);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!priv || priv->magic != ICNSS_MAGIC) {\n"
                "\t\ticnss_pr_err(\"Invalid drvdata for diag write: dev %pK, data %pK\\n\",\n"
                "\t\t\t     dev, priv);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (priv->magic != ICNSS_MAGIC) {\n"
                "\t\ticnss_pr_err(\"Invalid drvdata: magic 0x%x\\n\", priv->magic);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n",
                "\tif (!priv || priv->magic != ICNSS_MAGIC) {\n"
                "\t\ticnss_pr_err(\"Invalid drvdata for recovery: %pK\\n\", priv);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n",
            ),
            (
                "\tpriv->subsys = subsystem_get(\"wpss\");\n"
                "\tif (IS_ERR_OR_NULL(priv->subsys))\n"
                "\t\ticnss_pr_err(\"Failed to load wpss subsys, ret: %d\",\n"
                "\t\t\t     PTR_ERR(priv->subsys));\n",
                "\tpriv->subsys = subsystem_get(\"wpss\");\n"
                "\tif (IS_ERR_OR_NULL(priv->subsys)) {\n"
                "\t\ticnss_pr_err(\"Failed to load wpss subsys, ret: %ld\",\n"
                "\t\t\t     PTR_ERR(priv->subsys));\n"
                "\t\tpriv->subsys = NULL;\n"
                "\t}\n",
            ),
            (
                "\t\t\tif (priv->device_id == WCN6750_DEVICE_ID)\n"
                "\t\t\t\tiommu_set_fault_handler(priv->iommu_domain,\n"
                "\t\t\t\t\t\ticnss_smmu_fault_handler,\n"
                "\t\t\t\t\t\tpriv);\n",
                "\t\t\tif (priv->device_id == WCN6750_DEVICE_ID &&\n"
                "\t\t\t    priv->iommu_domain)\n"
                "\t\t\t\tiommu_set_fault_handler(priv->iommu_domain,\n"
                "\t\t\t\t\t\ticnss_smmu_fault_handler,\n"
                "\t\t\t\t\t\tpriv);\n",
            ),
            (
                "\trestart_level_data = kzalloc(sizeof(*restart_level_data), GFP_ATOMIC);\n"
                "\n"
                "\tif (!restart_level_data)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (!strcmp(fw, \"wpss\")) {\n"
                "\t\tif (restart_level == RESET_SUBSYS_COUPLED)\n"
                "\t\t\trestart_level_data->restart_level = ICNSS_ENABLE_M3_SSR;\n"
                "\t\telse\n"
                "\t\t\trestart_level_data->restart_level = ICNSS_DISABLE_M3_SSR;\n"
                "\n"
                "\t\ticnss_driver_event_post(penv, ICNSS_DRIVER_EVENT_SUBSYS_RESTART_LEVEL,\n"
                "\t\t\t\t\t0, restart_level_data);\n"
                "\t}\n",
                "\tif (!strcmp(fw, \"wpss\")) {\n"
                "\t\trestart_level_data = kzalloc(sizeof(*restart_level_data),\n"
                "\t\t\t\t\t     GFP_ATOMIC);\n"
                "\t\tif (!restart_level_data)\n"
                "\t\t\treturn;\n"
                "\t\tif (restart_level == RESET_SUBSYS_COUPLED)\n"
                "\t\t\trestart_level_data->restart_level = ICNSS_ENABLE_M3_SSR;\n"
                "\t\telse\n"
                "\t\t\trestart_level_data->restart_level = ICNSS_DISABLE_M3_SSR;\n"
                "\n"
                "\t\tif (icnss_driver_event_post(penv,\n"
                "\t\t\t\t\t    ICNSS_DRIVER_EVENT_SUBSYS_RESTART_LEVEL,\n"
                "\t\t\t\t\t    0, restart_level_data))\n"
                "\t\t\tkfree(restart_level_data);\n"
                "\t}\n",
            ),
            (
                "out_free_resources:\n"
                "\ticnss_put_resources(priv);\n"
                "out_reset_drvdata:\n"
                "\tdev_set_drvdata(dev, NULL);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static void icnss_unregister_power_supply_notifier(struct icnss_priv *priv)\n"
                "{\n"
                "\tif (priv->batt_psy)\n"
                "\t\tpower_supply_put(penv->batt_psy);\n"
                "\n"
                "\tif (priv->psf_supported) {\n"
                "\t\tflush_workqueue(priv->soc_update_wq);\n"
                "\t\tdestroy_workqueue(priv->soc_update_wq);\n"
                "\t\tpower_supply_unreg_notifier(&priv->psf_nb);\n"
                "\t}\n"
                "}\n",
                "out_free_resources:\n"
                "\tif (priv->psf_supported) {\n"
                "\t\tpower_supply_unreg_notifier(&priv->psf_nb);\n"
                "\t\tif (priv->soc_update_wq) {\n"
                "\t\t\tflush_workqueue(priv->soc_update_wq);\n"
                "\t\t\tdestroy_workqueue(priv->soc_update_wq);\n"
                "\t\t\tpriv->soc_update_wq = NULL;\n"
                "\t\t}\n"
                "\t\tpriv->psf_supported = false;\n"
                "\t}\n"
                "\tif (priv->batt_psy) {\n"
                "\t\tpower_supply_put(priv->batt_psy);\n"
                "\t\tpriv->batt_psy = NULL;\n"
                "\t}\n"
                "\ticnss_put_resources(priv);\n"
                "out_reset_drvdata:\n"
                "\tdev_set_drvdata(dev, NULL);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static void icnss_unregister_power_supply_notifier(struct icnss_priv *priv)\n"
                "{\n"
                "\tif (!priv)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (priv->psf_supported) {\n"
                "\t\tpower_supply_unreg_notifier(&priv->psf_nb);\n"
                "\t\tif (priv->soc_update_wq) {\n"
                "\t\t\tflush_workqueue(priv->soc_update_wq);\n"
                "\t\t\tdestroy_workqueue(priv->soc_update_wq);\n"
                "\t\t\tpriv->soc_update_wq = NULL;\n"
                "\t\t}\n"
                "\t\tpriv->psf_supported = false;\n"
                "\t}\n"
                "\n"
                "\tif (priv->batt_psy) {\n"
                "\t\tpower_supply_put(priv->batt_psy);\n"
                "\t\tpriv->batt_psy = NULL;\n"
                "\t}\n"
                "}\n",
            ),
            (
                "\tif (priv->magic != ICNSS_MAGIC) {\n"
                "\t\ticnss_pr_err(\"Invalid drvdata for pm suspend: dev %pK, data %pK, magic 0x%x\\n\",\n"
                "\t\t\t     dev, priv, priv->magic);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!priv || priv->magic != ICNSS_MAGIC) {\n"
                "\t\ticnss_pr_err(\"Invalid drvdata for pm suspend: dev %pK, data %pK\\n\",\n"
                "\t\t\t     dev, priv);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (priv->magic != ICNSS_MAGIC) {\n"
                "\t\ticnss_pr_err(\"Invalid drvdata for pm resume: dev %pK, data %pK, magic 0x%x\\n\",\n"
                "\t\t\t     dev, priv, priv->magic);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!priv || priv->magic != ICNSS_MAGIC) {\n"
                "\t\ticnss_pr_err(\"Invalid drvdata for pm resume: dev %pK, data %pK\\n\",\n"
                "\t\t\t     dev, priv);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (priv->magic != ICNSS_MAGIC) {\n"
                "\t\ticnss_pr_err(\"Invalid drvdata for pm suspend_noirq: dev %pK, data %pK, magic 0x%x\\n\",\n"
                "\t\t\t     dev, priv, priv->magic);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!priv || priv->magic != ICNSS_MAGIC) {\n"
                "\t\ticnss_pr_err(\"Invalid drvdata for pm suspend_noirq: dev %pK, data %pK\\n\",\n"
                "\t\t\t     dev, priv);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (priv->magic != ICNSS_MAGIC) {\n"
                "\t\ticnss_pr_err(\"Invalid drvdata for pm resume_noirq: dev %pK, data %pK, magic 0x%x\\n\",\n"
                "\t\t\t     dev, priv, priv->magic);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!priv || priv->magic != ICNSS_MAGIC) {\n"
                "\t\ticnss_pr_err(\"Invalid drvdata for pm resume_noirq: dev %pK, data %pK\\n\",\n"
                "\t\t\t     dev, priv);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "static int icnss_pm_runtime_suspend(struct device *dev)\n"
                "{\n"
                "\tstruct icnss_priv *priv = dev_get_drvdata(dev);\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (priv->device_id != WCN6750_DEVICE_ID) {\n",
                "static int icnss_pm_runtime_suspend(struct device *dev)\n"
                "{\n"
                "\tstruct icnss_priv *priv = dev_get_drvdata(dev);\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (!priv)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (priv->device_id != WCN6750_DEVICE_ID) {\n",
            ),
            (
                "static int icnss_pm_runtime_resume(struct device *dev)\n"
                "{\n"
                "\tstruct icnss_priv *priv = dev_get_drvdata(dev);\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (priv->device_id != WCN6750_DEVICE_ID) {\n",
                "static int icnss_pm_runtime_resume(struct device *dev)\n"
                "{\n"
                "\tstruct icnss_priv *priv = dev_get_drvdata(dev);\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (!priv)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (priv->device_id != WCN6750_DEVICE_ID) {\n",
            ),
            (
                "static int icnss_pm_runtime_idle(struct device *dev)\n"
                "{\n"
                "\tstruct icnss_priv *priv = dev_get_drvdata(dev);\n"
                "\n"
                "\tif (priv->device_id != WCN6750_DEVICE_ID) {\n",
                "static int icnss_pm_runtime_idle(struct device *dev)\n"
                "{\n"
                "\tstruct icnss_priv *priv = dev_get_drvdata(dev);\n"
                "\n"
                "\tif (!priv)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (priv->device_id != WCN6750_DEVICE_ID) {\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/icnss2/power.c",
        "/* COS17_R4_ICNSS_POWER_FIX */",
        "icnss2/power.c fix INIT_WORK race before notifier and CPR NULL MMIO deref",
        [
            (
                "\tpriv->psf_nb.notifier_call = icnss_battery_supply_callback;\n"
                "\tret = power_supply_reg_notifier(&priv->psf_nb);\n"
                "\tif (ret < 0) {\n"
                "\t\ticnss_pr_err(\"Power supply framework registration err: %d\\n\",\n"
                "\t\t\t     ret);\n"
                "\t\tgoto err_psf_registration;\n"
                "\t}\n"
                "\n"
                "\tINIT_WORK(&priv->soc_update_work, icnss_update_soc_level);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err_psf_registration:\n"
                "\tdestroy_workqueue(priv->soc_update_wq);\n",
                "\tINIT_WORK(&priv->soc_update_work, icnss_update_soc_level); /* COS17_R4_ICNSS_POWER_FIX */\n"
                "\tpriv->psf_nb.notifier_call = icnss_battery_supply_callback;\n"
                "\tret = power_supply_reg_notifier(&priv->psf_nb);\n"
                "\tif (ret < 0) {\n"
                "\t\ticnss_pr_err(\"Power supply framework registration err: %d\\n\",\n"
                "\t\t\t     ret);\n"
                "\t\tgoto err_psf_registration;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err_psf_registration:\n"
                "\tdestroy_workqueue(priv->soc_update_wq);\n"
                "\tpriv->soc_update_wq = NULL;\n",
            ),
            (
                "\tcpr_info->tcs_cmd_base_addr = res->start;\n"
                "\taddr_len = resource_size(res);\n"
                "\ticnss_pr_dbg(\"TCS CMD base address is %pa with length %pa\\n\",\n"
                "\t\t     &cpr_info->tcs_cmd_base_addr, &addr_len);\n"
                "\n"
                "\ttcs_cmd_base_addr = devm_ioremap_resource(&plat_dev->dev, res);\n"
                "\tif (IS_ERR(tcs_cmd_base_addr)) {\n"
                "\t\tret = PTR_ERR(tcs_cmd_base_addr);\n"
                "\t\ticnss_pr_err(\"Failed to map TCS CMD address, err = %d\\n\",\n"
                "\t\t\t     ret);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tcpr_info->tcs_cmd_base_addr_io = tcs_cmd_base_addr;\n",
                "\taddr_len = resource_size(res);\n"
                "\ttcs_cmd_base_addr = devm_ioremap_resource(&plat_dev->dev, res);\n"
                "\tif (IS_ERR(tcs_cmd_base_addr)) {\n"
                "\t\tret = PTR_ERR(tcs_cmd_base_addr);\n"
                "\t\ticnss_pr_err(\"Failed to map TCS CMD address, err = %d\\n\",\n"
                "\t\t\t     ret);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tcpr_info->tcs_cmd_base_addr = res->start;\n"
                "\tcpr_info->tcs_cmd_base_addr_io = tcs_cmd_base_addr;\n"
                "\ticnss_pr_dbg(\"TCS CMD base address is %pa with length %pa\\n\",\n"
                "\t\t     &cpr_info->tcs_cmd_base_addr, &addr_len);\n",
            ),
            (
                "\tif (cpr_info->tcs_cmd_base_addr == 0) {\n",
                "\tif (cpr_info->tcs_cmd_base_addr == 0 ||\n"
                "\t    !cpr_info->tcs_cmd_base_addr_io) {\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/icnss2/qmi.c",
        "/* COS17_R4_ICNSS_QMI_FIX */",
        "icnss2/qmi.c fix athdiag/get_info overflows, qdss OOB/loop, dummy BDF read, hang underflow, lookup leaks",
        [
            (
                "\tif (resp.resp.result != QMI_RESULT_SUCCESS_V01) {\n"
                "\t\ticnss_pr_err(\"WLAN mac req failed, result: %d, err: %d\\n\",\n"
                "\t\t\t     resp.resp.result);\n"
                "\t\tret = -resp.resp.result;\n"
                "\t}\n",
                "\tif (resp.resp.result != QMI_RESULT_SUCCESS_V01) { /* COS17_R4_ICNSS_QMI_FIX */\n"
                "\t\ticnss_pr_err(\"WLAN mac req failed, result: %d, err: %d\\n\",\n"
                "\t\t\t     resp.resp.result, resp.resp.error);\n"
                "\t\tret = -resp.resp.result;\n"
                "\t}\n",
            ),
            (
                "\tret = qmi_add_lookup(&priv->qmi_dms, DMS_SERVICE_ID_V01,\n"
                "\t\t\t     DMS_SERVICE_VERS_V01, 0);\n"
                "\tif (ret < 0)\n"
                "\t\ticnss_pr_err(\"Failed to add DMS lookup, err: %d\\n\", ret);\n",
                "\tret = qmi_add_lookup(&priv->qmi_dms, DMS_SERVICE_ID_V01,\n"
                "\t\t\t     DMS_SERVICE_VERS_V01, 0);\n"
                "\tif (ret < 0) {\n"
                "\t\ticnss_pr_err(\"Failed to add DMS lookup, err: %d\\n\", ret);\n"
                "\t\tqmi_handle_release(&priv->qmi_dms);\n"
                "\t}\n",
            ),
            (
                "\tif (ret > 0) {\n"
                "\t\ttemp = DUMMY_BDF_FILE_NAME;\n"
                "\t\tremaining = ICNSS_MAX_FILE_NAME;\n"
                "\t\tgoto bypass_bdf;\n",
                "\tif (ret > 0) {\n"
                "\t\ttemp = DUMMY_BDF_FILE_NAME;\n"
                "\t\tremaining = sizeof(DUMMY_BDF_FILE_NAME);\n"
                "\t\tgoto bypass_bdf;\n",
            ),
            (
                "\twhile (remaining && resp->end == 0) {\n"
                "\t\tret = qmi_txn_init(&priv->qmi, &txn,\n",
                "\twhile (remaining && resp->end == 0) {\n"
                "\t\tmemset(resp, 0, sizeof(*resp));\n"
                "\t\tret = qmi_txn_init(&priv->qmi, &txn,\n",
            ),
            (
                "\t\tif ((resp->total_size_valid == 1 &&\n"
                "\t\t     resp->total_size == total_size) &&\n"
                "\t\t    (resp->seg_id_valid == 1 && resp->seg_id == req->seg_id) &&\n"
                "\t\t    (resp->data_valid == 1 &&\n"
                "\t\t     resp->data_len <= QMI_WLFW_MAX_DATA_SIZE_V01) &&\n"
                "\t\t    resp->data_len <= remaining) {\n"
                "\t\t\tmemcpy(p_qdss_trace_data_temp,\n"
                "\t\t\t       resp->data, resp->data_len);\n",
                "\t\tif ((resp->total_size_valid == 1 &&\n"
                "\t\t     resp->total_size == total_size) &&\n"
                "\t\t    (resp->seg_id_valid == 1 && resp->seg_id == req->seg_id) &&\n"
                "\t\t    (resp->data_valid == 1 &&\n"
                "\t\t     resp->data_len <= QMI_WLFW_MAX_DATA_SIZE_V01) &&\n"
                "\t\t    resp->data_len <= remaining &&\n"
                "\t\t    (resp->data_len > 0 || (resp->end_valid && resp->end))) {\n"
                "\t\t\tif (resp->data_len)\n"
                "\t\t\t\tmemcpy(p_qdss_trace_data_temp,\n"
                "\t\t\t\t       resp->data, resp->data_len);\n",
            ),
            (
                "\tif (!resp->data_valid || resp->data_len < data_len) {\n"
                "\t\ticnss_pr_err(\"Athdiag read data is invalid, data_valid = %u, data_len = %u\\n\",\n"
                "\t\t\t     resp->data_valid, resp->data_len);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tmemcpy(data, resp->data, resp->data_len);\n",
                "\tif (!resp->data_valid || resp->data_len < data_len ||\n"
                "\t    data_len > QMI_WLFW_MAX_DATA_SIZE_V01) {\n"
                "\t\ticnss_pr_err(\"Athdiag read data is invalid, data_valid = %u, data_len = %u\\n\",\n"
                "\t\t\t     resp->data_valid, resp->data_len);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tmemcpy(data, resp->data, data_len);\n",
            ),
            (
                "\tif (ind_msg->hang_data_addr_offset_valid &&\n"
                "\t    (ind_msg->hang_data_addr_offset <= (priv->msa_mem_size -\n"
                "\t\t\t\t\t\t ind_msg->hang_data_length)))\n",
                "\tif (ind_msg->hang_data_addr_offset_valid &&\n"
                "\t    ind_msg->hang_data_length <= priv->msa_mem_size &&\n"
                "\t    (ind_msg->hang_data_addr_offset <= (priv->msa_mem_size -\n"
                "\t\t\t\t\t\t ind_msg->hang_data_length)))\n",
            ),
            (
                "\tif (ind_msg->hang_data_addr_offset_valid &&\n"
                "\t    (ind_msg->hang_data_addr_offset <= (priv->msa_mem_size -\n"
                "\t\t\t\t\tind_msg->hang_data_length)))\n",
                "\tif (ind_msg->hang_data_addr_offset_valid &&\n"
                "\t    ind_msg->hang_data_length <= priv->msa_mem_size &&\n"
                "\t    (ind_msg->hang_data_addr_offset <= (priv->msa_mem_size -\n"
                "\t\t\t\t\tind_msg->hang_data_length)))\n",
            ),
            (
                "\tpriv->qdss_mem_seg_len = ind_msg->mem_seg_len;\n"
                "\n"
                "\tif (priv->qdss_mem_seg_len > QMI_WLFW_MAX_NUM_MEM_SEG) {\n"
                "\t\ticnss_pr_err(\"Invalid seg len %u\\n\",\n"
                "\t\t\t     priv->qdss_mem_seg_len);\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tif (ind_msg->mem_seg_len > QMI_WLFW_MAX_NUM_MEM_SEG) {\n"
                "\t\ticnss_pr_err(\"Invalid seg len %u\\n\",\n"
                "\t\t\t     ind_msg->mem_seg_len);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tpriv->qdss_mem_seg_len = ind_msg->mem_seg_len;\n",
            ),
            (
                "\telse\n"
                "\t\tret = qmi_add_lookup(&priv->qmi, WLFW_SERVICE_ID_V01,\n"
                "\t\t\t\t     WLFW_SERVICE_VERS_V01,\n"
                "\t\t\t\t     WLFW_SERVICE_INS_ID_V01);\n"
                "\treturn ret;\n",
                "\telse\n"
                "\t\tret = qmi_add_lookup(&priv->qmi, WLFW_SERVICE_ID_V01,\n"
                "\t\t\t\t     WLFW_SERVICE_VERS_V01,\n"
                "\t\t\t\t     WLFW_SERVICE_INS_ID_V01);\n"
                "\tif (ret < 0)\n"
                "\t\tqmi_handle_release(&priv->qmi);\n"
                "\treturn ret;\n",
            ),
            (
                "\tif (cmd_len > QMI_WLFW_MAX_DATA_SIZE_V01)\n"
                "\t\treturn -EINVAL;\n",
                "\tif (cmd_len < 0 || cmd_len > QMI_WLFW_MAX_DATA_SIZE_V01 ||\n"
                "\t    (cmd_len && !cmd))\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\treq->type = type;\n"
                "\treq->data_len = cmd_len;\n"
                "\tmemcpy(req->data, cmd, req->data_len);\n",
                "\treq->type = type;\n"
                "\treq->data_len = cmd_len;\n"
                "\tif (req->data_len)\n"
                "\t\tmemcpy(req->data, cmd, req->data_len);\n",
            ),
        ],
    )

    # =========================================================================
    # 4. LLCC Slice (drivers/soc/qcom/llcc-slice.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/llcc-slice.c",
        "/* COS17_R4_LLCC_SLICE_FIX */",
        "llcc-slice.c fix num_banks div-by-zero and max_slices bitmap off-by-one/OOB",
        [
            (
                "\tif (IS_ERR_OR_NULL(desc))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&drv_data->lock);\n"
                "\tif (test_bit(desc->slice_id, drv_data->bitmap)) {\n",
                "\tif (IS_ERR_OR_NULL(desc) || desc->slice_id >= drv_data->max_slices) /* COS17_R4_LLCC_SLICE_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&drv_data->lock);\n"
                "\tif (test_bit(desc->slice_id, drv_data->bitmap)) {\n",
            ),
            (
                "\tif (IS_ERR_OR_NULL(desc))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&drv_data->lock);\n"
                "\tif (!test_bit(desc->slice_id, drv_data->bitmap)) {\n",
                "\tif (IS_ERR_OR_NULL(desc) || desc->slice_id >= drv_data->max_slices)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&drv_data->lock);\n"
                "\tif (!test_bit(desc->slice_id, drv_data->bitmap)) {\n",
            ),
            (
                "\tnum_banks &= LLCC_LB_CNT_MASK;\n"
                "\tnum_banks >>= LLCC_LB_CNT_SHIFT;\n"
                "\tdrv_data->num_banks = num_banks;\n"
                "\n"
                "\tfor (i = 0; i < sz; i++)\n"
                "\t\tif (llcc_cfg[i].slice_id > drv_data->max_slices)\n"
                "\t\t\tdrv_data->max_slices = llcc_cfg[i].slice_id;\n",
                "\tnum_banks &= LLCC_LB_CNT_MASK;\n"
                "\tnum_banks >>= LLCC_LB_CNT_SHIFT;\n"
                "\tif (!num_banks) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\tdrv_data->num_banks = num_banks;\n"
                "\n"
                "\tfor (i = 0; i < sz; i++)\n"
                "\t\tif (llcc_cfg[i].slice_id >= drv_data->max_slices)\n"
                "\t\t\tdrv_data->max_slices = llcc_cfg[i].slice_id + 1;\n",
            ),
        ],
    )

    # =========================================================================
    # 5. Memory Offline (drivers/soc/qcom/mem-offline.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/mem-offline.c",
        "/* COS17_R4_MEM_OFFLINE_FIX */",
        "mem-offline.c fix sysfs overflow/div0, pfn_valid ordering, bitmap OOB, notifier/kobj leaks",
        [
            (
                "\tfor (pfn = start_pfn; pfn < end_pfn && found < limit; ++pfn) {\n"
                "\t\tstruct page *page = pfn_to_page(pfn);\n"
                "\n"
                "\t\tif (!pfn_valid(pfn))\n"
                "\t\t\tcontinue;\n",
                "\tfor (pfn = start_pfn; pfn < end_pfn && found < limit; ++pfn) { /* COS17_R4_MEM_OFFLINE_FIX */\n"
                "\t\tstruct page *page;\n"
                "\n"
                "\t\tif (!pfn_valid(pfn))\n"
                "\t\t\tcontinue;\n"
                "\t\tpage = pfn_to_page(pfn);\n",
            ),
            (
                "\t\t\tfreepage_order = READ_ONCE(page_private(page));\n"
                "\t\t\tif (freepage_order > 0 && freepage_order < MAX_ORDER)\n"
                "\t\t\t\tpfn += (1 << page_private(page)) - 1;\n",
                "\t\t\tfreepage_order = READ_ONCE(page_private(page));\n"
                "\t\t\tif (freepage_order > 0 && freepage_order < MAX_ORDER)\n"
                "\t\t\t\tpfn += (1UL << freepage_order) - 1;\n",
            ),
            (
                "\t\tnew_start_bitmap = (new_base - movable_start) / section_size;\n"
                "\t\tbitmap_size = (new_end - new_base) / section_size;\n"
                "\t\tbitmap_set(&movable_bitmap, new_start_bitmap, bitmap_size);\n",
                "\t\tnew_start_bitmap = (new_base - movable_start) / section_size;\n"
                "\t\tbitmap_size = (new_end - new_base) / section_size;\n"
                "\t\tif (new_start_bitmap >= BITS_PER_LONG ||\n"
                "\t\t    bitmap_size > BITS_PER_LONG - new_start_bitmap) {\n"
                "\t\t\tof_node_put(node);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tbitmap_set(&movable_bitmap, new_start_bitmap, bitmap_size);\n",
            ),
            (
                "\tfor (i = 0; i <= tot_blks; i++) {\n"
                "\t\tpercent = (int)ktime_divns(total_time[i + mode * idx] * 100,\n"
                "\t\t\tktime_add(total_time[i + MEMORY_ONLINE * idx],\n"
                "\t\t\t\t\ttotal_time[i + MEMORY_OFFLINE * idx]));\n"
                "\n"
                "\t\tc += scnprintf(buf + c, sz - c, \"%d%%\\t\\t\", percent);\n"
                "\t}\n",
                "\tfor (i = 0; i <= tot_blks; i++) {\n"
                "\t\tktime_t denom = ktime_add(total_time[i + MEMORY_ONLINE * idx],\n"
                "\t\t\t\t\t  total_time[i + MEMORY_OFFLINE * idx]);\n"
                "\n"
                "\t\tpercent = denom ? (int)ktime_divns(total_time[i + mode * idx] * 100,\n"
                "\t\t\t\t\t\t   denom) : 0;\n"
                "\t\tc += scnprintf(buf + c, sz - c, \"%d%%\\t\\t\", percent);\n"
                "\t}\n",
            ),
            (
                "\tc += scnprintf(buf + c, sz, \"\\n\");\n"
                "\n"
                "\tc += scnprintf(buf + c, sz, \"\\n\");\n"
                "\tc += scnprintf(buf + c, sz, \"\\tOnline %%:\\t\");\n"
                "\tc += print_blk_residency_percentage(buf + c, sz - c,\n"
                "\t\t\ttot_blks, total_time, MEMORY_ONLINE);\n"
                "\n"
                "\tc += scnprintf(buf + c, sz, \"\\n\");\n"
                "\tc += scnprintf(buf + c, sz, \"\\tOffline %%:\\t\");\n"
                "\tc += print_blk_residency_percentage(buf + c, sz - c,\n"
                "\t\t\ttot_blks, total_time, MEMORY_OFFLINE);\n"
                "\tc += scnprintf(buf + c, sz, \"\\n\");\n"
                "\tc += scnprintf(buf + c, sz, \"\\n\");\n"
                "\n"
                "\tfor (i = 0; i <= tot_blks; i++)\n"
                "\t\ttotal = ktime_add(total,\n"
                "\t\t\tktime_add(total_time[i + MEMORY_ONLINE * idx],\n"
                "\t\t\t\t\ttotal_time[i + MEMORY_OFFLINE * idx]));\n"
                "\n"
                "\tfor (i = 0; i <= tot_blks; i++)\n"
                "\t\ttotal_online =  ktime_add(total_online,\n"
                "\t\t\t\ttotal_time[i + MEMORY_ONLINE * idx]);\n"
                "\n"
                "\ttotal_offline = ktime_sub(total, total_online);\n"
                "\n"
                "\tc += scnprintf(buf + c, sz,\n"
                "\t\t\t\t\t\"\\tAvg Online %%:\\t%d%%\\n\",\n"
                "\t\t\t\t\t((int)total_online * 100) / total);\n"
                "\tc += scnprintf(buf + c, sz,\n"
                "\t\t\t\t\t\"\\tAvg Offline %%:\\t%d%%\\n\",\n"
                "\t\t\t\t\t((int)total_offline * 100) / total);\n"
                "\n"
                "\tc += scnprintf(buf + c, sz, \"\\n\");\n",
                "\tc += scnprintf(buf + c, sz - c, \"\\n\");\n"
                "\n"
                "\tc += scnprintf(buf + c, sz - c, \"\\n\");\n"
                "\tc += scnprintf(buf + c, sz - c, \"\\tOnline %%:\\t\");\n"
                "\tc += print_blk_residency_percentage(buf + c, sz - c,\n"
                "\t\t\ttot_blks, total_time, MEMORY_ONLINE);\n"
                "\n"
                "\tc += scnprintf(buf + c, sz - c, \"\\n\");\n"
                "\tc += scnprintf(buf + c, sz - c, \"\\tOffline %%:\\t\");\n"
                "\tc += print_blk_residency_percentage(buf + c, sz - c,\n"
                "\t\t\ttot_blks, total_time, MEMORY_OFFLINE);\n"
                "\tc += scnprintf(buf + c, sz - c, \"\\n\");\n"
                "\tc += scnprintf(buf + c, sz - c, \"\\n\");\n"
                "\n"
                "\tfor (i = 0; i <= tot_blks; i++)\n"
                "\t\ttotal = ktime_add(total,\n"
                "\t\t\tktime_add(total_time[i + MEMORY_ONLINE * idx],\n"
                "\t\t\t\t\ttotal_time[i + MEMORY_OFFLINE * idx]));\n"
                "\n"
                "\tfor (i = 0; i <= tot_blks; i++)\n"
                "\t\ttotal_online =  ktime_add(total_online,\n"
                "\t\t\t\ttotal_time[i + MEMORY_ONLINE * idx]);\n"
                "\n"
                "\ttotal_offline = ktime_sub(total, total_online);\n"
                "\n"
                "\tc += scnprintf(buf + c, sz - c,\n"
                "\t\t\t\t\t\"\\tAvg Online %%:\\t%d%%\\n\",\n"
                "\t\t\t\t\ttotal ? (int)div64_s64(total_online * 100, total) : 0);\n"
                "\tc += scnprintf(buf + c, sz - c,\n"
                "\t\t\t\t\t\"\\tAvg Offline %%:\\t%d%%\\n\",\n"
                "\t\t\t\t\ttotal ? (int)div64_s64(total_offline * 100, total) : 0);\n"
                "\n"
                "\tc += scnprintf(buf + c, sz - c, \"\\n\");\n",
            ),
            (
                "\tif (sysfs_create_group(kobj, &mem_attr_group))\n"
                "\t\tkobject_put(kobj);\n"
                "\n"
                "\treturn 0;\n",
                "\tif (sysfs_create_group(kobj, &mem_attr_group)) {\n"
                "\t\tkobject_put(kobj);\n"
                "\t\tkobj = NULL;\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n",
            ),
            (
                "\tmigrate_wq = alloc_workqueue(\"reverse_migrate_wq\",\n"
                "\t\t\t\t\tWQ_UNBOUND | WQ_FREEZABLE, 0);\n"
                "\tif (!migrate_wq) {\n"
                "\t\tpr_err(\"Failed to create the worker for reverse migration\\n\");\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err_sysfs_remove_group;\n"
                "\t}\n",
                "\tmigrate_wq = alloc_workqueue(\"reverse_migrate_wq\",\n"
                "\t\t\t\t\tWQ_UNBOUND | WQ_FREEZABLE, 0);\n"
                "\tif (!migrate_wq) {\n"
                "\t\tpr_err(\"Failed to create the worker for reverse migration\\n\");\n"
                "\t\tunregister_hotmemory_notifier(&hotplug_memory_callback_nb);\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err_sysfs_remove_group;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 6. mem_buf_dma_buf (drivers/soc/qcom/mem_buf_dma_buf.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/mem_buf_dma_buf.c",
        "/* COS17_R4_MEM_BUF_DMABUF_FIX */",
        "mem_buf_dma_buf.c fix vm_pgoff overflow, vmap page array OOB, and unmapped DMA sync",
        [
            (
                "\tunsigned long addr = vma->vm_start;\n"
                "\tunsigned long offset = vma->vm_pgoff * PAGE_SIZE;\n"
                "\tint i, ret;\n",
                "\tunsigned long addr = vma->vm_start;\n"
                "\tunsigned long offset;\n"
                "\tint i, ret;\n"
                "\n"
                "\tif (vma->vm_pgoff > (ULONG_MAX >> PAGE_SHIFT)) /* COS17_R4_MEM_BUF_DMABUF_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\toffset = vma->vm_pgoff << PAGE_SHIFT;\n",
            ),
            (
                "\t\tBUG_ON(i >= npages);\n"
                "\t\tfor (j = 0; j < n_pages_this_seg; j++)\n"
                "\t\t\t*(tmp++) = page++;\n",
                "\t\tif (n_pages_this_seg < 0 ||\n"
                "\t\t    (size_t)(tmp - pages) + n_pages_this_seg > npages) {\n"
                "\t\t\tvfree(pages);\n"
                "\t\t\treturn ERR_PTR(-EINVAL);\n"
                "\t\t}\n"
                "\t\tfor (j = 0; j < n_pages_this_seg; j++)\n"
                "\t\t\t*(tmp++) = page++;\n",
            ),
            (
                "\tlist_for_each_entry(a, &import_buf->attachments, list) {\n"
                "\t\tret = mem_buf_sgl_sync_range(a->dev, a->table->sgl,\n"
                "\t\t\t\t\t     a->table->nents, offset, len,\n"
                "\t\t\t\t\t     direction, false);\n"
                "\t}\n",
                "\tlist_for_each_entry(a, &import_buf->attachments, list) {\n"
                "\t\tif (!a->dma_mapped)\n"
                "\t\t\tcontinue;\n"
                "\t\tret = mem_buf_sgl_sync_range(a->dev, a->table->sgl,\n"
                "\t\t\t\t\t     a->table->nents, offset, len,\n"
                "\t\t\t\t\t     direction, false);\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 7. MSM Minidump (drivers/soc/qcom/msm_minidump.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/msm_minidump.c",
        "/* COS17_R4_MSM_MINIDUMP_FIX */",
        "msm_minidump.c fix regno OOB, strtab OOB/memmove, shdr/phdr overlap, and init header error",
        [
            (
                "\tif ((strtab == NULL) || (name == NULL))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tret = idx;\n"
                "\tidx += strlcpy((strtab + idx), name, MAX_REGION_NAME_LENGTH);\n"
                "\tminidump_elfheader.strtable_idx = idx + 1;\n",
                "\tif ((strtab == NULL) || (name == NULL)) /* COS17_R4_MSM_MINIDUMP_FIX */\n"
                "\t\treturn 0;\n"
                "\tif (idx < 0 || idx + MAX_REGION_NAME_LENGTH > MAX_STRTBL_SIZE)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tret = idx;\n"
                "\tidx += strscpy((strtab + idx), name, MAX_REGION_NAME_LENGTH);\n"
                "\tif (idx < ret)\n"
                "\t\tidx = ret + MAX_REGION_NAME_LENGTH - 1;\n"
                "\tminidump_elfheader.strtable_idx = idx + 1;\n",
            ),
            (
                "\tif (validate_region(entry) || (regno >= MAX_NUM_ENTRIES))\n"
                "\t\treturn -EINVAL;\n",
                "\tif (validate_region(entry) || regno < 0 || (regno + 1) >= MAX_NUM_ENTRIES)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\t/* Clear name in string table */\n"
                "\tstrln = strlen(shname) + 1;\n"
                "\tmemmove(shname, shname + strln,\n"
                "\t\t(minidump_elfheader.strtable_idx - shdr->sh_name));\n"
                "\tminidump_elfheader.strtable_idx -= strln;\n",
                "\t/* Clear name in string table */\n"
                "\tstrln = strlen(shname) + 1;\n"
                "\tif (shdr->sh_name + strln <= minidump_elfheader.strtable_idx) {\n"
                "\t\tmemmove(shname, shname + strln,\n"
                "\t\t\t(minidump_elfheader.strtable_idx - shdr->sh_name - strln));\n"
                "\t\tminidump_elfheader.strtable_idx -= strln;\n"
                "\t}\n",
            ),
            (
                "\tminidump_elfheader.shdr = shdr = (struct elf_shdr *)(ehdr + 1);\n"
                "\tminidump_elfheader.phdr = phdr =\n"
                "\t\t\t\t (struct elf_phdr *)(shdr + MAX_NUM_ENTRIES);\n"
                "\tphdr_off = sizeof(*ehdr) + (sizeof(*shdr) * MAX_NUM_ENTRIES);\n",
                "\tminidump_elfheader.shdr = shdr = (struct elf_shdr *)(ehdr + 1);\n"
                "\tminidump_elfheader.phdr = phdr =\n"
                "\t\t\t\t (struct elf_phdr *)(shdr + MAX_NUM_ENTRIES + 4);\n"
                "\tphdr_off = sizeof(*ehdr) + (sizeof(*shdr) * (MAX_NUM_ENTRIES + 4));\n",
            ),
            (
                "\tminidump_elfheader.strtable_idx = 1;\n"
                "\tstrtbl_off = sizeof(*ehdr) +\n"
                "\t\t\t((sizeof(*phdr) + sizeof(*shdr)) * MAX_NUM_ENTRIES);\n",
                "\tminidump_elfheader.strtable_idx = 1;\n"
                "\tstrtbl_off = sizeof(*ehdr) +\n"
                "\t\t\t((sizeof(*phdr) + sizeof(*shdr)) * (MAX_NUM_ENTRIES + 4));\n",
            ),
            (
                "\tbanner = (char *)ehdr + strtbl_off + MAX_STRTBL_SIZE;\n"
                "\tstrlcpy(banner, linux_banner, MAX_STRTBL_SIZE);\n",
                "\tbanner = (char *)ehdr + strtbl_off + MAX_STRTBL_SIZE;\n"
                "\tstrlcpy(banner, linux_banner, elfh_size - (strtbl_off + MAX_STRTBL_SIZE));\n",
            ),
            (
                "\t/* First entry would be ELF header */\n"
                "\tmd_ss_toc->ss_region_count = 1;\n"
                "\tmsm_minidump_add_header();\n"
                "\n"
                "\t/* Add pending entries to HLOS TOC */\n"
                "\tspin_lock_irqsave(&mdt_lock, flags);\n"
                "\tmd_ss_toc->md_ss_toc_init = 1;\n"
                "\tmd_ss_toc->md_ss_enable_status = MD_SS_ENABLED;\n"
                "\tfor (i = 0; i < pendings; i++) {\n",
                "\t/* First entry would be ELF header */\n"
                "\tmd_ss_toc->ss_region_count = 1;\n"
                "\tif (msm_minidump_add_header()) {\n"
                "\t\tkfree(minidump_table.md_regions);\n"
                "\t\tminidump_table.md_regions = NULL;\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\t/* Add pending entries to HLOS TOC */\n"
                "\tspin_lock_irqsave(&mdt_lock, flags);\n"
                "\tmd_ss_toc->md_ss_toc_init = 1;\n"
                "\tmd_ss_toc->md_ss_enable_status = MD_SS_ENABLED;\n"
                "\tif (pendings >= MAX_NUM_ENTRIES)\n"
                "\t\tpendings = MAX_NUM_ENTRIES - 1;\n"
                "\tfor (i = 0; i < pendings; i++) {\n",
            ),
        ],
    )

    # =========================================================================
    # 8. MSM Subsystem Restart (drivers/soc/qcom/msm_subsystem_restart.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/msm_subsystem_restart.c",
        "/* COS17_R4_MSM_SSR_FIX */",
        "msm_subsystem_restart.c fix subsys_unregister NULL deref, restart_orders OOB, IS_ERR device_create, ref/wlock leaks",
        [
            (
                "\tpr_debug(\"Changing subsys [%s] fw_name to [%s]\\n\", name, fw_name);\n"
                "\tstrlcpy(subsys->desc->fw_name, fw_name,\n"
                "\t\tsizeof(subsys->desc->fw_name));\n"
                "\n"
                "\treturn 0;\n",
                "\tpr_debug(\"Changing subsys [%s] fw_name to [%s]\\n\", name, fw_name); /* COS17_R4_MSM_SSR_FIX */\n"
                "\tstrlcpy(subsys->desc->fw_name, fw_name,\n"
                "\t\tsizeof(subsys->desc->fw_name));\n"
                "\tput_device(&subsys->dev);\n"
                "\n"
                "\treturn 0;\n",
            ),
            (
                "\tsubsys_d = find_subsys_device(subsys->desc->poff_depends_on);\n"
                "\tif (subsys_d)\n"
                "\t\tsubsystem_put(subsys_d);\n",
                "\tsubsys_d = find_subsys_device(subsys->desc->poff_depends_on);\n"
                "\tif (subsys_d) {\n"
                "\t\tsubsystem_put(subsys_d);\n"
                "\t\tput_device(&subsys_d->dev);\n"
                "\t}\n",
            ),
            (
                "\tif (system_state == SYSTEM_RESTART\n"
                "\t\t|| system_state == SYSTEM_POWER_OFF) {\n"
                "\t\tWARN(1, \"SSR aborted: %s, system reboot/shutdown is under way\\n\",\n"
                "\t\t\tdesc->name);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&track->lock);\n"
                "\tdo_epoch_check(dev);\n"
                "\n"
                "\tif (dev->track.state == SUBSYS_OFFLINE) {\n"
                "\t\tmutex_unlock(&track->lock);\n"
                "\t\tWARN(1, \"SSR aborted: %s subsystem not online\\n\", desc->name);\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tif (system_state == SYSTEM_RESTART\n"
                "\t\t|| system_state == SYSTEM_POWER_OFF) {\n"
                "\t\tWARN(1, \"SSR aborted: %s, system reboot/shutdown is under way\\n\",\n"
                "\t\t\tdesc->name);\n"
                "\t\tspin_lock_irqsave(&track->s_lock, flags);\n"
                "\t\ttrack->p_state = SUBSYS_NORMAL;\n"
                "\t\tspin_unlock_irqrestore(&track->s_lock, flags);\n"
                "\t\t__pm_relax(dev->ssr_wlock);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&track->lock);\n"
                "\tdo_epoch_check(dev);\n"
                "\n"
                "\tif (dev->track.state == SUBSYS_OFFLINE) {\n"
                "\t\tmutex_unlock(&track->lock);\n"
                "\t\tWARN(1, \"SSR aborted: %s subsystem not online\\n\", desc->name);\n"
                "\t\tspin_lock_irqsave(&track->s_lock, flags);\n"
                "\t\ttrack->p_state = SUBSYS_NORMAL;\n"
                "\t\tspin_unlock_irqrestore(&track->s_lock, flags);\n"
                "\t\t__pm_relax(dev->ssr_wlock);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\tif (system_state == SYSTEM_RESTART\n"
                "\t\t|| system_state == SYSTEM_POWER_OFF) {\n"
                "\t\tpr_err(\"%s crashed during a system poweroff/shutdown.\\n\", name);\n"
                "\t\treturn -EBUSY;\n"
                "\t}\n"
                "\n"
                "\tpr_info(\"Restart sequence requested for %s, restart_level = %s.\\n\",\n"
                "\t\tname, restart_levels[dev->restart_level]);\n"
                "\n"
                "\tif (disable_restart_work == DISABLE_SSR) {\n"
                "\t\tpr_warn(\"subsys-restart: Ignoring restart request for %s\\n\",\n"
                "\t\t\t\t\t\t\t\t\tname);\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\tif (system_state == SYSTEM_RESTART\n"
                "\t\t|| system_state == SYSTEM_POWER_OFF) {\n"
                "\t\tpr_err(\"%s crashed during a system poweroff/shutdown.\\n\", name);\n"
                "\t\tmodule_put(dev->owner);\n"
                "\t\tput_device(&dev->dev);\n"
                "\t\treturn -EBUSY;\n"
                "\t}\n"
                "\n"
                "\tpr_info(\"Restart sequence requested for %s, restart_level = %s.\\n\",\n"
                "\t\tname, restart_levels[dev->restart_level]);\n"
                "\n"
                "\tif (disable_restart_work == DISABLE_SSR) {\n"
                "\t\tpr_warn(\"subsys-restart: Ignoring restart request for %s\\n\",\n"
                "\t\t\t\t\t\t\t\t\tname);\n"
                "\t\tmodule_put(dev->owner);\n"
                "\t\tput_device(&dev->dev);\n"
                "\t\treturn 0;\n"
                "\t}\n",
            ),
            (
                "\tif (!dev)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tif (!get_device(&dev->dev))\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\ttrack = subsys_get_track(dev);\n",
                "\tif (!dev)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\ttrack = subsys_get_track(dev);\n",
            ),
            (
                "\tif (!device_create(char_class, subsys_dev->desc->dev, dev_no,\n"
                "\t\t\tNULL, \"subsys_%s\", subsys_dev->desc->name)) {\n"
                "\t\tpr_err(\"Failed to create subsys_%s device\\n\",\n"
                "\t\t\t\t\t\tsubsys_dev->desc->name);\n"
                "\t\tgoto fail_unregister_cdev_region;\n"
                "\t}\n",
                "\t{\n"
                "\t\tstruct device *cdev_dev = device_create(char_class,\n"
                "\t\t\tsubsys_dev->desc->dev, dev_no, NULL,\n"
                "\t\t\t\"subsys_%s\", subsys_dev->desc->name);\n"
                "\t\tif (IS_ERR(cdev_dev)) {\n"
                "\t\t\tret = PTR_ERR(cdev_dev);\n"
                "\t\t\tpr_err(\"Failed to create subsys_%s device: %d\\n\",\n"
                "\t\t\t\t\t\tsubsys_dev->desc->name, ret);\n"
                "\t\t\tgoto fail_unregister_cdev_region;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tlist_for_each_entry(tmp, &ssr_order_list, list) {\n"
                "\t\tfor (i = 0; i < count; i++) {\n"
                "\t\t\tfor (j = 0; j < count; j++) {\n"
                "\t\t\t\tif (order->device_ptrs[j] !=\n"
                "\t\t\t\t\ttmp->device_ptrs[i])\n"
                "\t\t\t\t\tcontinue;\n"
                "\t\t\t\telse\n"
                "\t\t\t\t\tnum++;\n"
                "\t\t\t}\n"
                "\t\t}\n",
                "\tlist_for_each_entry(tmp, &ssr_order_list, list) {\n"
                "\t\tnum = 0;\n"
                "\t\tfor (i = 0; i < tmp->count; i++) {\n"
                "\t\t\tfor (j = 0; j < count; j++) {\n"
                "\t\t\t\tif (order->device_ptrs[j] !=\n"
                "\t\t\t\t\ttmp->device_ptrs[i])\n"
                "\t\t\t\t\tcontinue;\n"
                "\t\t\t\telse\n"
                "\t\t\t\t\tnum++;\n"
                "\t\t\t}\n"
                "\t\t}\n",
            ),
            (
                "void subsys_unregister(struct subsys_device *subsys)\n"
                "{\n"
                "\tstruct subsys_device *subsys_dev, *tmp;\n"
                "\tstruct device_node *device = subsys->desc->dev->of_node;\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(subsys))\n"
                "\t\treturn;\n",
                "void subsys_unregister(struct subsys_device *subsys)\n"
                "{\n"
                "\tstruct subsys_device *subsys_dev, *tmp;\n"
                "\tstruct device_node *device;\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(subsys))\n"
                "\t\treturn;\n"
                "\tdevice = subsys->desc->dev->of_node;\n",
            ),
        ],
    )

    # =========================================================================
    # 9. PMIC GLINK (drivers/soc/qcom/pmic_glink.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/pmic_glink.c",
        "/* COS17_R4_PMIC_GLINK_FIX */",
        "pmic_glink.c fix probe/remove ordering UAF, rpdev TOCTOU, hdr len check, signed len compare",
        [
            (
                "\tif (!client->pgdev->rpdev || !atomic_read(&client->pgdev->state)) {\n"
                "\t\tpr_err(\"Error in sending data for client %s\\n\", client->name);\n"
                "\t\treturn -ENOTCONN;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&client->lock);\n"
                "\trc = rpmsg_send(client->pgdev->rpdev->ept, data, len);\n"
                "\tmutex_unlock(&client->lock);\n"
                "\n"
                "\tif (rc < 0)\n"
                "\t\tpr_err(\"Failed to send data [%*ph] for client %s, rc=%d\\n\",\n"
                "\t\t\tlen, data, client->name, rc);\n"
                "\n"
                "\tif (!rc && client->pgdev->log_enable) {\n",
                "\tmutex_lock(&client->lock); /* COS17_R4_PMIC_GLINK_FIX */\n"
                "\t{\n"
                "\t\tstruct rpmsg_device *rpdev = READ_ONCE(client->pgdev->rpdev);\n"
                "\n"
                "\t\tif (!rpdev || !atomic_read(&client->pgdev->state)) {\n"
                "\t\t\tmutex_unlock(&client->lock);\n"
                "\t\t\tpr_err(\"Error in sending data for client %s\\n\", client->name);\n"
                "\t\t\treturn -ENOTCONN;\n"
                "\t\t}\n"
                "\t\trc = rpmsg_send(rpdev->ept, data, len);\n"
                "\t}\n"
                "\tmutex_unlock(&client->lock);\n"
                "\n"
                "\tif (rc < 0)\n"
                "\t\tpr_err(\"Failed to send data [%*ph] for client %s, rc=%d\\n\",\n"
                "\t\t\tlen, data, client->name, rc);\n"
                "\n"
                "\tif (!rc && client->pgdev->log_enable &&\n"
                "\t    len >= sizeof(struct pmic_glink_hdr)) {\n",
            ),
            (
                "\tif (len < sizeof(struct pmic_glink_hdr)) {\n",
                "\tif (len < (int)sizeof(struct pmic_glink_hdr)) {\n",
            ),
            (
                "\tif (pgdev->subsys_name) {\n"
                "\t\tpgdev->ssr_nb.notifier_call = pmic_glink_ssr_notifier_cb;\n"
                "\t\tpgdev->subsys_handle = subsys_notif_register_notifier(\n"
                "\t\t\t\t\t\t\tpgdev->subsys_name,\n"
                "\t\t\t\t\t\t\t&pgdev->ssr_nb);\n"
                "\t\tif (IS_ERR(pgdev->subsys_handle)) {\n"
                "\t\t\trc = PTR_ERR(pgdev->subsys_handle);\n"
                "\t\t\tpr_err(\"Failed in subsys_notif_register_notifier %d\\n\",\n"
                "\t\t\t\trc);\n"
                "\t\t\tgoto error_subsys;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (pgdev->pdr_service_name) {\n"
                "\t\tpgdev->serv_loc_nb.notifier_call = pmic_glink_serv_loc_cb;\n"
                "\t\trc = get_service_location(pgdev->channel_name,\n"
                "\t\t\t\tpgdev->pdr_service_name, &pgdev->serv_loc_nb);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"Failed in get_service_location rc=%d\\n\", rc);\n"
                "\t\t\tgoto error_service;\n"
                "\t\t}\n"
                "\n"
                "\t\tpr_debug(\"Registering PDR for path_name: %s service_name: %s\\n\",\n"
                "\t\t\tpgdev->pdr_path_name, pgdev->pdr_service_name);\n"
                "\t}\n"
                "\n"
                "\tdev_set_drvdata(dev, pgdev);\n"
                "\tpgdev->dev = dev;\n"
                "\n"
                "\tpmic_glink_dev_add(pgdev);\n"
                "\tpmic_glink_add_debugfs(pgdev);\n"
                "\tdevice_init_wakeup(pgdev->dev, true);\n"
                "\n"
                "\tpr_debug(\"%s probed successfully\\n\", pgdev->channel_name);\n"
                "\treturn 0;\n"
                "\n"
                "error_service:\n"
                "\tsubsys_notif_unregister_notifier(pgdev->subsys_handle, &pgdev->ssr_nb);\n"
                "error_subsys:\n"
                "\tidr_destroy(&pgdev->client_idr);\n"
                "\tdestroy_workqueue(pgdev->rx_wq);\n"
                "\treturn rc;\n"
                "}\n"
                "\n"
                "static int pmic_glink_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct pmic_glink_dev *pgdev = dev_get_drvdata(&pdev->dev);\n"
                "\n"
                "\tservice_notif_unregister_notifier(pgdev->pdr_handle, &pgdev->pdr_nb);\n"
                "\tsubsys_notif_unregister_notifier(pgdev->subsys_handle, &pgdev->ssr_nb);\n"
                "\tdevice_init_wakeup(pgdev->dev, false);\n"
                "\tdebugfs_remove_recursive(pgdev->debugfs_dir);\n"
                "\tflush_workqueue(pgdev->rx_wq);\n"
                "\tdestroy_workqueue(pgdev->rx_wq);\n"
                "\tidr_destroy(&pgdev->client_idr);\n"
                "\tof_platform_depopulate(&pdev->dev);\n"
                "\tpgdev->child_probed = false;\n"
                "\tpmic_glink_dev_remove(pgdev);\n",
                "\tdev_set_drvdata(dev, pgdev);\n"
                "\tpgdev->dev = dev;\n"
                "\tdevice_init_wakeup(pgdev->dev, true);\n"
                "\n"
                "\tif (pgdev->subsys_name) {\n"
                "\t\tpgdev->ssr_nb.notifier_call = pmic_glink_ssr_notifier_cb;\n"
                "\t\tpgdev->subsys_handle = subsys_notif_register_notifier(\n"
                "\t\t\t\t\t\t\tpgdev->subsys_name,\n"
                "\t\t\t\t\t\t\t&pgdev->ssr_nb);\n"
                "\t\tif (IS_ERR(pgdev->subsys_handle)) {\n"
                "\t\t\trc = PTR_ERR(pgdev->subsys_handle);\n"
                "\t\t\tpgdev->subsys_handle = NULL;\n"
                "\t\t\tpr_err(\"Failed in subsys_notif_register_notifier %d\\n\",\n"
                "\t\t\t\trc);\n"
                "\t\t\tgoto error_subsys;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (pgdev->pdr_service_name) {\n"
                "\t\tpgdev->serv_loc_nb.notifier_call = pmic_glink_serv_loc_cb;\n"
                "\t\trc = get_service_location(pgdev->channel_name,\n"
                "\t\t\t\tpgdev->pdr_service_name, &pgdev->serv_loc_nb);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"Failed in get_service_location rc=%d\\n\", rc);\n"
                "\t\t\tgoto error_service;\n"
                "\t\t}\n"
                "\n"
                "\t\tpr_debug(\"Registering PDR for path_name: %s service_name: %s\\n\",\n"
                "\t\t\tpgdev->pdr_path_name, pgdev->pdr_service_name);\n"
                "\t}\n"
                "\n"
                "\tpmic_glink_dev_add(pgdev);\n"
                "\tpmic_glink_add_debugfs(pgdev);\n"
                "\n"
                "\tpr_debug(\"%s probed successfully\\n\", pgdev->channel_name);\n"
                "\treturn 0;\n"
                "\n"
                "error_service:\n"
                "\tif (pgdev->subsys_handle)\n"
                "\t\tsubsys_notif_unregister_notifier(pgdev->subsys_handle, &pgdev->ssr_nb);\n"
                "error_subsys:\n"
                "\tdevice_init_wakeup(pgdev->dev, false);\n"
                "\tidr_destroy(&pgdev->client_idr);\n"
                "\tdestroy_workqueue(pgdev->rx_wq);\n"
                "\treturn rc;\n"
                "}\n"
                "\n"
                "static int pmic_glink_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct pmic_glink_dev *pgdev = dev_get_drvdata(&pdev->dev);\n"
                "\n"
                "\tif (pgdev->pdr_handle)\n"
                "\t\tservice_notif_unregister_notifier(pgdev->pdr_handle, &pgdev->pdr_nb);\n"
                "\tif (pgdev->subsys_handle)\n"
                "\t\tsubsys_notif_unregister_notifier(pgdev->subsys_handle, &pgdev->ssr_nb);\n"
                "\tdebugfs_remove_recursive(pgdev->debugfs_dir);\n"
                "\tof_platform_depopulate(&pdev->dev);\n"
                "\tpgdev->child_probed = false;\n"
                "\tpmic_glink_dev_remove(pgdev);\n"
                "\tcancel_work_sync(&pgdev->init_work);\n"
                "\tflush_workqueue(pgdev->rx_wq);\n"
                "\tdestroy_workqueue(pgdev->rx_wq);\n"
                "\tidr_destroy(&pgdev->client_idr);\n"
                "\tdevice_init_wakeup(pgdev->dev, false);\n",
            ),
        ],
    )

    # =========================================================================
    # 10. QBT Handler (drivers/soc/qcom/qbt_handler.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/qbt_handler.c",
        "/* COS17_R4_QBT_HANDLER_FIX */",
        "qbt_handler.c fix stack leak, scratch_buf race, copy_to_user/poll returns, probe/remove UAF",
        [
            (
                "\tstruct fd_event finger_event;\n",
                "\tstruct fd_event finger_event = { 0 }; /* COS17_R4_QBT_HANDLER_FIX */\n",
            ),
            (
                "\tminor_no = iminor(filp->f_path.dentry->d_inode);\n"
                "\tscratch_buf = &drvdata->scrath_buf;\n"
                "\tmemset(scratch_buf, 0, sizeof(*scratch_buf));\n",
                "\tminor_no = iminor(filp->f_path.dentry->d_inode);\n"
                "\tscratch_buf = &drvdata->scrath_buf;\n",
            ),
            (
                "\tif (minor_no == MINOR_NUM_FD) {\n"
                "\t\tmutex_lock(&drvdata->fd_events_mutex);\n"
                "\n"
                "\t\tscratch_buf->num_events = kfifo_len(&drvdata->fd_events);\n",
                "\tif (minor_no == MINOR_NUM_FD) {\n"
                "\t\tmutex_lock(&drvdata->fd_events_mutex);\n"
                "\t\tmemset(scratch_buf, 0, sizeof(*scratch_buf));\n"
                "\n"
                "\t\tscratch_buf->num_events = kfifo_len(&drvdata->fd_events);\n",
            ),
            (
                "\tif (num_bytes != 0)\n"
                "\t\tpr_warn(\"Could not copy %zd bytes\\n\", num_bytes);\n"
                "\treturn num_bytes;\n",
                "\tif (num_bytes != 0) {\n"
                "\t\tpr_warn(\"Could not copy %zd bytes\\n\", num_bytes);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\treturn 0;\n",
            ),
            (
                "\t__poll_t mask = 0;\n"
                "\tint minor_no = -1;\n"
                "\n"
                "\tif (!filp || !filp->private_data) {\n"
                "\t\tpr_err(\"NULL pointer passed\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\t__poll_t mask = 0;\n"
                "\tint minor_no = -1;\n"
                "\n"
                "\tif (!filp || !filp->private_data) {\n"
                "\t\tpr_err(\"NULL pointer passed\\n\");\n"
                "\t\treturn EPOLLERR;\n"
                "\t}\n",
            ),
            (
                "\t\tif (kfifo_len(&drvdata->ipc_events) > 0)\n"
                "\t\t\tmask |= (POLLIN | POLLRDNORM);\n"
                "\t} else {\n"
                "\t\tpr_err(\"Invalid minor number\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\t\tif (kfifo_len(&drvdata->ipc_events) > 0)\n"
                "\t\t\tmask |= (POLLIN | POLLRDNORM);\n"
                "\t} else {\n"
                "\t\tpr_err(\"Invalid minor number\\n\");\n"
                "\t\treturn EPOLLERR;\n"
                "\t}\n",
            ),
            (
                "\tret = cdev_add(&drvdata->qbt_ipc_cdev,\n"
                "\t\t\tMKDEV(major_no, MINOR_NUM_IPC), 1);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"cdev_add failed for ipc %d\\n\", ret);\n"
                "\t\tgoto err_cdev_add;\n"
                "\t}\n"
                "\n"
                "\tdrvdata->qbt_class = class_create(THIS_MODULE,\n"
                "\t\t\t\t\t   drvdata->qbt_node);\n"
                "\tif (IS_ERR(drvdata->qbt_class)) {\n"
                "\t\tret = PTR_ERR(drvdata->qbt_class);\n"
                "\t\tpr_err(\"class_create failed %d\\n\", ret);\n"
                "\t\tgoto err_class_create;\n"
                "\t}\n"
                "\n"
                "\tdevice = device_create(drvdata->qbt_class, NULL,\n"
                "\t\t\t       drvdata->qbt_fd_cdev.dev, drvdata,\n"
                "\t\t\t       \"%s_fd\", drvdata->qbt_node);\n"
                "\tif (IS_ERR(device)) {\n"
                "\t\tret = PTR_ERR(device);\n"
                "\t\tpr_err(\"fd device_create failed %d\\n\", ret);\n"
                "\t\tgoto err_dev_create;\n"
                "\t}\n"
                "\n"
                "\tdevice = device_create(drvdata->qbt_class, NULL,\n"
                "\t\t\t\tdrvdata->qbt_ipc_cdev.dev, drvdata,\n"
                "\t\t\t\t\"%s_ipc\", drvdata->qbt_node);\n"
                "\tif (IS_ERR(device)) {\n"
                "\t\tret = PTR_ERR(device);\n"
                "\t\tpr_err(\"ipc device_create failed %d\\n\", ret);\n"
                "\t\tgoto err_dev_create;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "err_dev_create:\n"
                "\tclass_destroy(drvdata->qbt_class);\n"
                "err_class_create:\n"
                "\tcdev_del(&drvdata->qbt_fd_cdev);\n"
                "\tcdev_del(&drvdata->qbt_ipc_cdev);\n"
                "err_cdev_add:\n"
                "\tunregister_chrdev_region(drvdata->qbt_fd_cdev.dev, 1);\n"
                "\tunregister_chrdev_region(drvdata->qbt_ipc_cdev.dev, 1);\n",
                "\tret = cdev_add(&drvdata->qbt_ipc_cdev,\n"
                "\t\t\tMKDEV(major_no, MINOR_NUM_IPC), 1);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"cdev_add failed for ipc %d\\n\", ret);\n"
                "\t\tgoto err_ipc_cdev_add;\n"
                "\t}\n"
                "\n"
                "\tdrvdata->qbt_class = class_create(THIS_MODULE,\n"
                "\t\t\t\t\t   drvdata->qbt_node);\n"
                "\tif (IS_ERR(drvdata->qbt_class)) {\n"
                "\t\tret = PTR_ERR(drvdata->qbt_class);\n"
                "\t\tpr_err(\"class_create failed %d\\n\", ret);\n"
                "\t\tgoto err_class_create;\n"
                "\t}\n"
                "\n"
                "\tdevice = device_create(drvdata->qbt_class, NULL,\n"
                "\t\t\t       drvdata->qbt_fd_cdev.dev, drvdata,\n"
                "\t\t\t       \"%s_fd\", drvdata->qbt_node);\n"
                "\tif (IS_ERR(device)) {\n"
                "\t\tret = PTR_ERR(device);\n"
                "\t\tpr_err(\"fd device_create failed %d\\n\", ret);\n"
                "\t\tgoto err_dev_create;\n"
                "\t}\n"
                "\n"
                "\tdevice = device_create(drvdata->qbt_class, NULL,\n"
                "\t\t\t\tdrvdata->qbt_ipc_cdev.dev, drvdata,\n"
                "\t\t\t\t\"%s_ipc\", drvdata->qbt_node);\n"
                "\tif (IS_ERR(device)) {\n"
                "\t\tret = PTR_ERR(device);\n"
                "\t\tpr_err(\"ipc device_create failed %d\\n\", ret);\n"
                "\t\tgoto err_ipc_dev_create;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "err_ipc_dev_create:\n"
                "\tdevice_destroy(drvdata->qbt_class, drvdata->qbt_fd_cdev.dev);\n"
                "err_dev_create:\n"
                "\tclass_destroy(drvdata->qbt_class);\n"
                "err_class_create:\n"
                "\tcdev_del(&drvdata->qbt_ipc_cdev);\n"
                "err_ipc_cdev_add:\n"
                "\tcdev_del(&drvdata->qbt_fd_cdev);\n"
                "err_cdev_add:\n"
                "\tunregister_chrdev_region(dev_no, 2);\n",
            ),
            (
                "\trc = qbt_create_input_device(drvdata);\n"
                "\tif (rc < 0)\n"
                "\t\tgoto end;\n"
                "\tINIT_KFIFO(drvdata->fd_events);\n"
                "\tINIT_KFIFO(drvdata->ipc_events);\n"
                "\tinit_waitqueue_head(&drvdata->read_wait_queue_fd);\n"
                "\tinit_waitqueue_head(&drvdata->read_wait_queue_ipc);\n"
                "\n"
                "\trc = setup_fd_gpio_irq(pdev, drvdata);\n"
                "\tif (rc < 0)\n"
                "\t\tgoto end;\n"
                "\tdrvdata->fd_gpio.irq_enabled = false;\n"
                "\tif (drvdata->is_wuhb_connected)\n"
                "\t\tdisable_irq(drvdata->fd_gpio.irq);\n"
                "\n"
                "\trc = setup_ipc_irq(pdev, drvdata);\n"
                "\tif (rc < 0)\n"
                "\t\tgoto end;\n"
                "\tdrvdata->fw_ipc.irq_enabled = false;\n"
                "\tdisable_irq(drvdata->fw_ipc.irq);\n"
                "\n"
                "\trc = device_init_wakeup(&pdev->dev, 1);\n"
                "\tif (rc < 0)\n"
                "\t\tgoto end;\n"
                "\n"
                "\tqbt_touch_handler.private = drvdata;\n"
                "\tINIT_WORK(&drvdata->fd_touch.work, qbt_touch_work_func);\n"
                "\tfor (slot = 0; slot < MT_MAX_FINGERS; slot++) {\n"
                "\t\tdrvdata->fd_touch.current_events[slot].id = -1;\n"
                "\t\tdrvdata->fd_touch.last_events[slot].id = -1;\n"
                "\t}\n"
                "\trc = input_register_handler(&qbt_touch_handler);\n"
                "\tif (rc < 0)\n"
                "\t\tpr_err(\"Failed to register input handler: %d\\n\", rc);\n"
                "\n"
                "end:\n"
                "\tpr_debug(\"exit : %d\\n\", rc);\n"
                "\treturn rc;\n"
                "}\n"
                "\n"
                "static int qbt_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct qbt_drvdata *drvdata = platform_get_drvdata(pdev);\n"
                "\n"
                "\tmutex_destroy(&drvdata->mutex);\n"
                "\tmutex_destroy(&drvdata->fd_events_mutex);\n"
                "\tmutex_destroy(&drvdata->ipc_events_mutex);\n"
                "\n"
                "\tdevice_destroy(drvdata->qbt_class, drvdata->qbt_fd_cdev.dev);\n"
                "\tdevice_destroy(drvdata->qbt_class, drvdata->qbt_ipc_cdev.dev);\n"
                "\n"
                "\tclass_destroy(drvdata->qbt_class);\n"
                "\tcdev_del(&drvdata->qbt_fd_cdev);\n"
                "\tcdev_del(&drvdata->qbt_ipc_cdev);\n"
                "\tunregister_chrdev_region(drvdata->qbt_fd_cdev.dev, 1);\n"
                "\tunregister_chrdev_region(drvdata->qbt_ipc_cdev.dev, 1);\n"
                "\n"
                "\tdevice_init_wakeup(&pdev->dev, 0);\n"
                "\tinput_unregister_handler(&qbt_touch_handler);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
                "\trc = qbt_create_input_device(drvdata);\n"
                "\tif (rc < 0)\n"
                "\t\tgoto err_dev_unreg;\n"
                "\tINIT_KFIFO(drvdata->fd_events);\n"
                "\tINIT_KFIFO(drvdata->ipc_events);\n"
                "\tinit_waitqueue_head(&drvdata->read_wait_queue_fd);\n"
                "\tinit_waitqueue_head(&drvdata->read_wait_queue_ipc);\n"
                "\n"
                "\trc = setup_fd_gpio_irq(pdev, drvdata);\n"
                "\tif (rc < 0)\n"
                "\t\tgoto err_input_unreg;\n"
                "\tdrvdata->fd_gpio.irq_enabled = false;\n"
                "\tif (drvdata->is_wuhb_connected)\n"
                "\t\tdisable_irq(drvdata->fd_gpio.irq);\n"
                "\n"
                "\trc = setup_ipc_irq(pdev, drvdata);\n"
                "\tif (rc < 0)\n"
                "\t\tgoto err_input_unreg;\n"
                "\tdrvdata->fw_ipc.irq_enabled = false;\n"
                "\tdisable_irq(drvdata->fw_ipc.irq);\n"
                "\n"
                "\trc = device_init_wakeup(&pdev->dev, 1);\n"
                "\tif (rc < 0)\n"
                "\t\tgoto err_input_unreg;\n"
                "\n"
                "\tqbt_touch_handler.private = drvdata;\n"
                "\tINIT_WORK(&drvdata->fd_touch.work, qbt_touch_work_func);\n"
                "\tfor (slot = 0; slot < MT_MAX_FINGERS; slot++) {\n"
                "\t\tdrvdata->fd_touch.current_events[slot].id = -1;\n"
                "\t\tdrvdata->fd_touch.last_events[slot].id = -1;\n"
                "\t}\n"
                "\trc = input_register_handler(&qbt_touch_handler);\n"
                "\tif (rc < 0) {\n"
                "\t\tpr_err(\"Failed to register input handler: %d\\n\", rc);\n"
                "\t\tqbt_touch_handler.private = NULL;\n"
                "\t\tdevice_init_wakeup(&pdev->dev, 0);\n"
                "\t\tgoto err_input_unreg;\n"
                "\t}\n"
                "\tgoto end;\n"
                "\n"
                "err_input_unreg:\n"
                "\tif (drvdata->in_dev)\n"
                "\t\tinput_unregister_device(drvdata->in_dev);\n"
                "err_dev_unreg:\n"
                "\tdevice_destroy(drvdata->qbt_class, drvdata->qbt_fd_cdev.dev);\n"
                "\tdevice_destroy(drvdata->qbt_class, drvdata->qbt_ipc_cdev.dev);\n"
                "\tclass_destroy(drvdata->qbt_class);\n"
                "\tcdev_del(&drvdata->qbt_fd_cdev);\n"
                "\tcdev_del(&drvdata->qbt_ipc_cdev);\n"
                "\tunregister_chrdev_region(drvdata->qbt_fd_cdev.dev, 2);\n"
                "end:\n"
                "\tpr_debug(\"exit : %d\\n\", rc);\n"
                "\treturn rc;\n"
                "}\n"
                "\n"
                "static int qbt_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct qbt_drvdata *drvdata = platform_get_drvdata(pdev);\n"
                "\n"
                "\tinput_unregister_handler(&qbt_touch_handler);\n"
                "\tqbt_touch_handler.private = NULL;\n"
                "\tcancel_work_sync(&drvdata->fd_touch.work);\n"
                "\tcancel_work_sync(&drvdata->fd_gpio.work);\n"
                "\tcancel_work_sync(&drvdata->fw_ipc.work);\n"
                "\n"
                "\tdevice_destroy(drvdata->qbt_class, drvdata->qbt_fd_cdev.dev);\n"
                "\tdevice_destroy(drvdata->qbt_class, drvdata->qbt_ipc_cdev.dev);\n"
                "\n"
                "\tclass_destroy(drvdata->qbt_class);\n"
                "\tcdev_del(&drvdata->qbt_fd_cdev);\n"
                "\tcdev_del(&drvdata->qbt_ipc_cdev);\n"
                "\tunregister_chrdev_region(drvdata->qbt_fd_cdev.dev, 2);\n"
                "\n"
                "\tif (drvdata->in_dev)\n"
                "\t\tinput_unregister_device(drvdata->in_dev);\n"
                "\tdevice_init_wakeup(&pdev->dev, 0);\n"
                "\n"
                "\tmutex_destroy(&drvdata->mutex);\n"
                "\tmutex_destroy(&drvdata->fd_events_mutex);\n"
                "\tmutex_destroy(&drvdata->ipc_events_mutex);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 11. QCOM IPCC (drivers/soc/qcom/qcom_ipcc.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/qcom_ipcc.c",
        "/* COS17_R4_QCOM_IPCC_FIX */",
        "qcom_ipcc.c fix uninitialized of_node_put on failed phandle parse and unbalanced disable_irq_wake",
        [
            (
                "\t\t\tret = of_parse_phandle_with_args(client_dn, \"mboxes\",\n"
                "\t\t\t\t\t\t\"#mbox-cells\", j, &curr_ph);\n"
                "\t\t\tof_node_put(curr_ph.np);\n"
                "\t\t\tif (!ret && curr_ph.np == controller_dn) {\n",
                "\t\t\tret = of_parse_phandle_with_args(client_dn, \"mboxes\", /* COS17_R4_QCOM_IPCC_FIX */\n"
                "\t\t\t\t\t\t\"#mbox-cells\", j, &curr_ph);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tof_node_put(curr_ph.np);\n"
                "\t\t\tif (curr_ph.np == controller_dn) {\n",
            ),
            (
                "\tdisable_irq_wake(proto_data->irq);\n"
                "\tif (proto_data->num_chans)\n",
                "\tif (proto_data->num_chans)\n",
            ),
        ],
    )

    # =========================================================================
    # 12. CDSP Loader (drivers/soc/qcom/qdsp6v2/cdsp-loader.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/qdsp6v2/cdsp-loader.c",
        "/* COS17_R4_CDSP_LOADER_FIX */",
        "cdsp-loader.c fix cdsp_private ordering/UAF, dangling ERR_PTR, error returns, and kobject leak",
        [
            (
                "\tif (!pdev) {\n"
                "\t\tpr_err(\"%s: Platform device null\\n\", __func__);\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\n"
                "\tif (!pdev->dev.of_node) {\n"
                "\t\tdev_err(&pdev->dev,\n"
                "\t\t\t\"%s: Device tree information missing\\n\", __func__);\n"
                "\n"
                "\t\tgoto fail;\n"
                "\t}\n",
                "\tif (!pdev) { /* COS17_R4_CDSP_LOADER_FIX */\n"
                "\t\tpr_err(\"%s: Platform device null\\n\", __func__);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\n"
                "\tif (!pdev->dev.of_node) {\n"
                "\t\tdev_err(&pdev->dev,\n"
                "\t\t\t\"%s: Device tree information missing\\n\", __func__);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto fail;\n"
                "\t}\n",
            ),
            (
                "\t\t\tif (!priv) {\n"
                "\t\t\t\tdev_err(&pdev->dev,\n"
                "\t\t\t\t\"%s: Private data get failed\\n\", __func__);\n"
                "\t\t\t\tgoto fail;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tdev_dbg(&pdev->dev, \"%s: calling subsystem_get on %s\\n\",\n"
                "\t\t\t\t\t__func__, img_name);\n"
                "\t\t\tpriv->pil_h = subsystem_get(\"cdsp\");\n"
                "\t\t\tif (IS_ERR(priv->pil_h)) {\n"
                "\t\t\t\tdev_err(&pdev->dev, \"%s: subsystem_get failed with error %d\\n\",\n"
                "\t\t\t\t\t__func__, (int)(PTR_ERR(priv->pil_h)));\n"
                "\t\t\t\tgoto fail;\n"
                "\t\t\t}\n",
                "\t\t\tif (!priv) {\n"
                "\t\t\t\tdev_err(&pdev->dev,\n"
                "\t\t\t\t\"%s: Private data get failed\\n\", __func__);\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\tgoto fail;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tdev_dbg(&pdev->dev, \"%s: calling subsystem_get on %s\\n\",\n"
                "\t\t\t\t\t__func__, img_name);\n"
                "\t\t\tpriv->pil_h = subsystem_get(\"cdsp\");\n"
                "\t\t\tif (IS_ERR(priv->pil_h)) {\n"
                "\t\t\t\trc = PTR_ERR(priv->pil_h);\n"
                "\t\t\t\tpriv->pil_h = NULL;\n"
                "\t\t\t\tdev_err(&pdev->dev, \"%s: subsystem_get failed with error %d\\n\",\n"
                "\t\t\t\t\t__func__, rc);\n"
                "\t\t\t\tgoto fail;\n"
                "\t\t\t}\n",
            ),
            (
                "static void cdsp_loader_unload(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct cdsp_loader_private *priv = NULL;\n"
                "\n"
                "\tpriv = platform_get_drvdata(pdev);\n"
                "\n"
                "\tif (!priv)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (priv->pil_h) {\n"
                "\t\tdev_dbg(&pdev->dev, \"%s: calling subsystem_put\\n\", __func__);\n"
                "\t\tsubsystem_put(priv->pil_h);\n"
                "\t\tpriv->pil_h = NULL;\n"
                "\t}\n"
                "}\n",
                "static void cdsp_loader_unload(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct cdsp_loader_private *priv = NULL;\n"
                "\n"
                "\tif (!pdev)\n"
                "\t\treturn;\n"
                "\n"
                "\tpriv = platform_get_drvdata(pdev);\n"
                "\n"
                "\tif (!priv)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (priv->pil_h) {\n"
                "\t\tdev_dbg(&pdev->dev, \"%s: calling subsystem_put\\n\", __func__);\n"
                "\t\tsubsystem_put(priv->pil_h);\n"
                "\t\tpriv->pil_h = NULL;\n"
                "\t}\n"
                "\tcdsp_state = CDSP_SUBSYS_DOWN;\n"
                "}\n",
            ),
            (
                "\tret = sysfs_create_group(priv->boot_cdsp_obj, priv->attr_group);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"%s: sysfs create group failed %d\\n\",\n"
                "\t\t\t\t\t\t\t__func__, ret);\n"
                "\t\tgoto error_return;\n"
                "\t}\n"
                "\n"
                "\tcdsp_private = pdev;\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "error_return:\n"
                "\n"
                "\tif (priv->boot_cdsp_obj) {\n"
                "\t\tkobject_del(priv->boot_cdsp_obj);\n"
                "\t\tpriv->boot_cdsp_obj = NULL;\n"
                "\t}\n",
                "\tcdsp_private = pdev;\n"
                "\tret = sysfs_create_group(priv->boot_cdsp_obj, priv->attr_group);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"%s: sysfs create group failed %d\\n\",\n"
                "\t\t\t\t\t\t\t__func__, ret);\n"
                "\t\tcdsp_private = NULL;\n"
                "\t\tgoto error_return;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "error_return:\n"
                "\n"
                "\tif (priv->boot_cdsp_obj) {\n"
                "\t\tkobject_put(priv->boot_cdsp_obj);\n"
                "\t\tpriv->boot_cdsp_obj = NULL;\n"
                "\t}\n",
            ),
            (
                "\tif (priv->boot_cdsp_obj) {\n"
                "\t\tsysfs_remove_group(priv->boot_cdsp_obj, priv->attr_group);\n"
                "\t\tkobject_del(priv->boot_cdsp_obj);\n"
                "\t\tpriv->boot_cdsp_obj = NULL;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n",
                "\tif (priv->boot_cdsp_obj) {\n"
                "\t\tsysfs_remove_group(priv->boot_cdsp_obj, priv->attr_group);\n"
                "\t\tkobject_put(priv->boot_cdsp_obj);\n"
                "\t\tpriv->boot_cdsp_obj = NULL;\n"
                "\t}\n"
                "\tcdsp_private = NULL;\n"
                "\tcdsp_state = CDSP_SUBSYS_DOWN;\n"
                "\n"
                "\treturn 0;\n",
            ),
        ],
    )

    # =========================================================================
    # 13. QMI Encode/Decode & Interface (qmi_encdec.c, qmi_interface.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/qmi_encdec.c",
        "/* COS17_R4_QMI_ENCDEC_FIX */",
        "qmi_encdec.c fix stale data_len_value upper bytes, tlv_len/msg_len underflow, and struct TLV header accounting",
        [
            (
                "\t\tcase QMI_DATA_LEN:\n"
                "\t\t\tmemcpy(&data_len_value, buf_src, temp_ei->elem_size);\n",
                "\t\tcase QMI_DATA_LEN: /* COS17_R4_QMI_ENCDEC_FIX */\n"
                "\t\t\tdata_len_value = 0;\n"
                "\t\t\tmemcpy(&data_len_value, buf_src, temp_ei->elem_size);\n",
            ),
            (
                "\t\tcase QMI_STRUCT:\n"
                "\t\t\trc = qmi_encode_struct_elem(temp_ei, buf_dst, buf_src,\n"
                "\t\t\t\t\t\t    data_len_value,\n"
                "\t\t\t\t\t\t    out_buf_len - encoded_bytes,\n"
                "\t\t\t\t\t\t    enc_level + 1);\n",
                "\t\tcase QMI_STRUCT:\n"
                "\t\t{\n"
                "\t\t\tsize_t used = (size_t)(buf_dst - (u8 *)out_buf);\n"
                "\t\t\tif (used > out_buf_len)\n"
                "\t\t\t\treturn -ETOOSMALL;\n"
                "\t\t\trc = qmi_encode_struct_elem(temp_ei, buf_dst, buf_src,\n"
                "\t\t\t\t\t\t    data_len_value,\n"
                "\t\t\t\t\t\t    out_buf_len - used,\n"
                "\t\t\t\t\t\t    enc_level + 1);\n"
                "\t\t}\n",
            ),
            (
                "\t\tif (temp_ei->data_type == QMI_DATA_LEN) {\n"
                "\t\t\tdata_len_sz = temp_ei->elem_size == sizeof(u8) ?\n"
                "\t\t\t\t\tsizeof(u8) : sizeof(u16);\n"
                "\t\t\trc = qmi_decode_basic_elem(&data_len_value, buf_src,\n"
                "\t\t\t\t\t\t   1, data_len_sz,\n"
                "\t\t\t\t\t\t   in_buf_len - decoded_bytes);\n"
                "\t\t\tif (rc < 0)\n"
                "\t\t\t\treturn rc;\n"
                "\n"
                "\t\t\tmemcpy(buf_dst, &data_len_value, sizeof(u32));\n"
                "\t\t\ttemp_ei = temp_ei + 1;\n"
                "\t\t\tbuf_dst = out_c_struct + temp_ei->offset;\n"
                "\t\t\ttlv_len -= data_len_sz;\n"
                "\t\t\tUPDATE_DECODE_VARIABLES(buf_src, decoded_bytes, rc);\n"
                "\t\t}\n",
                "\t\tif (temp_ei->data_type == QMI_DATA_LEN) {\n"
                "\t\t\tdata_len_sz = temp_ei->elem_size == sizeof(u8) ?\n"
                "\t\t\t\t\tsizeof(u8) : sizeof(u16);\n"
                "\t\t\tif (tlv_len < data_len_sz)\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\tdata_len_value = 0;\n"
                "\t\t\trc = qmi_decode_basic_elem(&data_len_value, buf_src,\n"
                "\t\t\t\t\t\t   1, data_len_sz,\n"
                "\t\t\t\t\t\t   in_buf_len - decoded_bytes);\n"
                "\t\t\tif (rc < 0)\n"
                "\t\t\t\treturn rc;\n"
                "\n"
                "\t\t\tmemcpy(buf_dst, &data_len_value, sizeof(u32));\n"
                "\t\t\ttemp_ei = temp_ei + 1;\n"
                "\t\t\tbuf_dst = out_c_struct + temp_ei->offset;\n"
                "\t\t\ttlv_len -= data_len_sz;\n"
                "\t\t\tUPDATE_DECODE_VARIABLES(buf_src, decoded_bytes, rc);\n"
                "\t\t}\n",
            ),
            (
                "\tif (!c_struct || !buf || !len)\n"
                "\t\treturn -EINVAL;\n",
                "\tif (!c_struct || !buf || len < sizeof(struct qmi_header))\n"
                "\t\treturn -EINVAL;\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/qmi_interface.c",
        "/* COS17_R4_QMI_IFACE_FIX */",
        "qmi_interface.c fix qmi->sock UAF/NULL deref in net_reset, set_sndtimeo, handle_release, and init unwind",
        [
            (
                "\tstruct socket *sock;\n"
                "\tlong timeo = qmi->sock->sk->sk_sndtimeo;\n"
                "\n"
                "\tsock = qmi_sock_create(qmi, &sq);\n"
                "\tif (IS_ERR(sock))\n"
                "\t\treturn;\n"
                "\n"
                "\tqmi_recv_del_server(qmi, -1, -1);\n"
                "\n"
                "\tif (qmi->ops.net_reset)\n"
                "\t\tqmi->ops.net_reset(qmi);\n"
                "\n"
                "\tmutex_lock(&qmi->sock_lock);\n"
                "\t/* Already qmi_handle_release() started */\n"
                "\tif (!qmi->sock) {\n"
                "\t\tsock_release(sock);\n"
                "\t\tmutex_unlock(&qmi->sock_lock);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tsock_release(qmi->sock);\n"
                "\tqmi->sock = sock;\n"
                "\tqmi->sq = sq;\n"
                "\tqmi->sock->sk->sk_sndtimeo = timeo;\n",
                "\tstruct socket *sock;\n"
                "\tlong timeo; /* COS17_R4_QMI_IFACE_FIX */\n"
                "\n"
                "\tsock = qmi_sock_create(qmi, &sq);\n"
                "\tif (IS_ERR(sock))\n"
                "\t\treturn;\n"
                "\n"
                "\tqmi_recv_del_server(qmi, -1, -1);\n"
                "\n"
                "\tif (qmi->ops.net_reset)\n"
                "\t\tqmi->ops.net_reset(qmi);\n"
                "\n"
                "\tmutex_lock(&qmi->sock_lock);\n"
                "\t/* Already qmi_handle_release() started */\n"
                "\tif (!qmi->sock) {\n"
                "\t\tsock_release(sock);\n"
                "\t\tmutex_unlock(&qmi->sock_lock);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\ttimeo = qmi->sock->sk->sk_sndtimeo;\n"
                "\tsock_release(qmi->sock);\n"
                "\tqmi->sock = sock;\n"
                "\tqmi->sq = sq;\n"
                "\tqmi->sock->sk->sk_sndtimeo = timeo;\n",
            ),
            (
                "\tmutex_lock(&qmi->sock_lock);\n"
                "\tqmi->sock->sk->sk_sndtimeo = timeo;\n"
                "\tmutex_unlock(&qmi->sock_lock);\n",
                "\tmutex_lock(&qmi->sock_lock);\n"
                "\tif (qmi->sock)\n"
                "\t\tqmi->sock->sk->sk_sndtimeo = timeo;\n"
                "\tmutex_unlock(&qmi->sock_lock);\n",
            ),
            (
                "err_destroy_wq:\n"
                "\tdestroy_workqueue(qmi->wq);\n"
                "err_free_recv_buf:\n"
                "\tkfree(qmi->recv_buf);\n"
                "\n"
                "\treturn ret;\n",
                "err_destroy_wq:\n"
                "\tqmi->sock = NULL;\n"
                "\tdestroy_workqueue(qmi->wq);\n"
                "\tqmi->wq = NULL;\n"
                "err_free_recv_buf:\n"
                "\tkfree(qmi->recv_buf);\n"
                "\tqmi->recv_buf = NULL;\n"
                "\n"
                "\treturn ret;\n",
            ),
            (
                "\tmutex_lock(&qmi->sock_lock);\n"
                "\tsock = qmi->sock;\n"
                "\trcu_assign_sk_user_data(sock->sk, NULL);\n"
                "\tsynchronize_rcu();\n"
                "\tsock_release(sock);\n"
                "\tqmi->sock = NULL;\n"
                "\tmutex_unlock(&qmi->sock_lock);\n",
                "\tmutex_lock(&qmi->sock_lock);\n"
                "\tsock = qmi->sock;\n"
                "\tif (sock) {\n"
                "\t\trcu_assign_sk_user_data(sock->sk, NULL);\n"
                "\t\tsynchronize_rcu();\n"
                "\t\tsock_release(sock);\n"
                "\t\tqmi->sock = NULL;\n"
                "\t}\n"
                "\tmutex_unlock(&qmi->sock_lock);\n",
            ),
        ],
    )

    # =========================================================================
    # 14. QSEE IPC IRQ & Bridge (qsee_ipc_irq.c, qsee_ipc_irq_bridge.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/qsee_ipc_irq.c",
        "/* COS17_R4_QSEE_IPC_IRQ_FIX */",
        "qsee_ipc_irq.c validate irq_count > 0 and idx < irq_count before bank write",
        [
            (
                "\tirq_count = platform_irq_count(pdev);\n"
                "\tqirq->banks = devm_kzalloc(dev, sizeof(*qirq->banks) * irq_count,\n"
                "\t\t\t\t   GFP_KERNEL);\n"
                "\tif (!qirq->banks)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tqirq->num_banks = irq_count;\n"
                "\tfor (i = 0; data[i].name; i++) {\n"
                "\t\tidx = of_property_match_string(dev->of_node, \"interrupt-names\",\n"
                "\t\t\t\t\t       data[i].name);\n"
                "\t\tif (idx < 0)\n"
                "\t\t\treturn -EINVAL;\n",
                "\tirq_count = platform_irq_count(pdev); /* COS17_R4_QSEE_IPC_IRQ_FIX */\n"
                "\tif (irq_count <= 0)\n"
                "\t\treturn irq_count ? irq_count : -EINVAL;\n"
                "\tqirq->banks = devm_kcalloc(dev, irq_count, sizeof(*qirq->banks),\n"
                "\t\t\t\t   GFP_KERNEL);\n"
                "\tif (!qirq->banks)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tqirq->num_banks = irq_count;\n"
                "\tfor (i = 0; data[i].name; i++) {\n"
                "\t\tidx = of_property_match_string(dev->of_node, \"interrupt-names\",\n"
                "\t\t\t\t\t       data[i].name);\n"
                "\t\tif (idx < 0 || idx >= irq_count)\n"
                "\t\t\treturn -EINVAL;\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/qsee_ipc_irq_bridge.c",
        "/* COS17_R4_QSEE_IPC_BRIDGE_FIX */",
        "qsee_ipc_irq_bridge.c fix inverted log_ctx check, IRQ UAF, ERR_PTR/devp/of_node leaks, chrdev region arg",
        [
            (
                "\tbool in_reset;\n"
                "};\n",
                "\tbool in_reset;\n"
                "\tbool irq_requested; /* COS17_R4_QSEE_IPC_BRIDGE_FIX */\n"
                "};\n",
            ),
            (
                "static void qiib_driver_data_deinit(void)\n"
                "{\n"
                "\tif (!qiib_info->log_ctx)\n"
                "\t\tipc_log_context_destroy(qiib_info->log_ctx);\n",
                "static void qiib_driver_data_deinit(void)\n"
                "{\n"
                "\tif (qiib_info->log_ctx)\n"
                "\t\tipc_log_context_destroy(qiib_info->log_ctx);\n",
            ),
            (
                "\tif (IS_ERR_OR_NULL(devp->notifier_handle)) {\n"
                "\t\tQIIB_ERR(\"%s: Could not register SSR notifier cb\\n\", __func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto missing_key;\n"
                "\t}\n"
                "\n"
                "\tret = request_irq(devp->irq_line, qiib_irq_handler, irqtype,\n"
                "\t\t\tdevp->dev_name, devp);\n"
                "\tif (ret < 0) {\n"
                "\t\tQIIB_ERR(\"%s: request_irq() failed on %d\\n\", __func__,\n"
                "\t\t\t\tdevp->irq_line);\n"
                "\t\tgoto req_irq_fail;\n"
                "\t}\n"
                "\n"
                "\treturn ret;\n"
                "\n"
                "req_irq_fail:\n"
                "\tsubsys_notif_unregister_notifier(devp->notifier_handle,\t&devp->nb);\n",
                "\tif (IS_ERR_OR_NULL(devp->notifier_handle)) {\n"
                "\t\tQIIB_ERR(\"%s: Could not register SSR notifier cb\\n\", __func__);\n"
                "\t\tdevp->notifier_handle = NULL;\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto missing_key;\n"
                "\t}\n"
                "\n"
                "\tret = request_irq(devp->irq_line, qiib_irq_handler, irqtype,\n"
                "\t\t\tdevp->dev_name, devp);\n"
                "\tif (ret < 0) {\n"
                "\t\tQIIB_ERR(\"%s: request_irq() failed on %d\\n\", __func__,\n"
                "\t\t\t\tdevp->irq_line);\n"
                "\t\tgoto req_irq_fail;\n"
                "\t}\n"
                "\tdevp->irq_requested = true;\n"
                "\n"
                "\treturn ret;\n"
                "\n"
                "req_irq_fail:\n"
                "\tsubsys_notif_unregister_notifier(devp->notifier_handle,\t&devp->nb);\n"
                "\tdevp->notifier_handle = NULL;\n",
            ),
            (
                "\t\tif (devp->notifier_handle)\n"
                "\t\t\tsubsys_notif_unregister_notifier(devp->notifier_handle,\n"
                "\t\t\t\t\t\t\t\t&devp->nb);\n"
                "\t\tkfree(devp);\n"
                "\t}\n"
                "\tmutex_unlock(&qiib_info->list_lock);\n"
                "\n"
                "\tif (!IS_ERR_OR_NULL(qiib_info->classp)) {\n"
                "\t\tclass_destroy(qiib_info->classp);\n"
                "\t\tqiib_info->classp = NULL;\n"
                "\t}\n"
                "\n"
                "\tunregister_chrdev_region(MAJOR(qiib_info->dev_num), qiib_info->nports);\n",
                "\t\tif (devp->irq_requested) {\n"
                "\t\t\tfree_irq(devp->irq_line, devp);\n"
                "\t\t\tdevp->irq_requested = false;\n"
                "\t\t}\n"
                "\t\tif (!IS_ERR_OR_NULL(devp->notifier_handle)) {\n"
                "\t\t\tsubsys_notif_unregister_notifier(devp->notifier_handle,\n"
                "\t\t\t\t\t\t\t\t&devp->nb);\n"
                "\t\t\tdevp->notifier_handle = NULL;\n"
                "\t\t}\n"
                "\t\tkfree(devp);\n"
                "\t}\n"
                "\tmutex_unlock(&qiib_info->list_lock);\n"
                "\n"
                "\tif (!IS_ERR_OR_NULL(qiib_info->classp)) {\n"
                "\t\tclass_destroy(qiib_info->classp);\n"
                "\t\tqiib_info->classp = NULL;\n"
                "\t}\n"
                "\n"
                "\tunregister_chrdev_region(qiib_info->dev_num, qiib_info->nports);\n",
            ),
            (
                "\t\tunregister_chrdev_region(MAJOR(qiib_info->dev_num),\n"
                "\t\t\t\t\t\tqiib_info->nports);\n",
                "\t\tunregister_chrdev_region(qiib_info->dev_num,\n"
                "\t\t\t\t\t\tqiib_info->nports);\n",
            ),
            (
                "\t\tret = qiib_parse_node(node, devp);\n"
                "\t\tif (ret) {\n"
                "\t\t\tQIIB_ERR(\"%s:qiib_parse_node failed %d\\n\", __func__, i);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\n"
                "\t\tret = qiib_add_device(devp, i);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tQIIB_ERR(\"%s: add [%s] device failed ret=%d\\n\",\n"
                "\t\t\t\t\t__func__, devp->dev_name, ret);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\n"
                "\t\tret = qiib_init_notifs(node, devp);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tQIIB_ERR(\"%s: qiib_init_notifs failed ret=%d\\n\",\n"
                "\t\t\t\t\t__func__, ret);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n",
                "\t\tret = qiib_parse_node(node, devp);\n"
                "\t\tif (ret) {\n"
                "\t\t\tQIIB_ERR(\"%s:qiib_parse_node failed %d\\n\", __func__, i);\n"
                "\t\t\tkfree(devp);\n"
                "\t\t\tof_node_put(node);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\n"
                "\t\tret = qiib_add_device(devp, i);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tQIIB_ERR(\"%s: add [%s] device failed ret=%d\\n\",\n"
                "\t\t\t\t\t__func__, devp->dev_name, ret);\n"
                "\t\t\tkfree(devp);\n"
                "\t\t\tof_node_put(node);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\n"
                "\t\tret = qiib_init_notifs(node, devp);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tQIIB_ERR(\"%s: qiib_init_notifs failed ret=%d\\n\",\n"
                "\t\t\t\t\t__func__, ret);\n"
                "\t\t\tof_node_put(node);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n",
            ),
            (
                "\tif (ret) {\n"
                "\t\tQIIB_ERR(\"%s: platform driver register failed %d\\n\",\n"
                "\t\t\t__func__, ret);\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\tif (ret) {\n"
                "\t\tQIIB_ERR(\"%s: platform driver register failed %d\\n\",\n"
                "\t\t\t__func__, ret);\n"
                "\t\tqiib_driver_data_deinit();\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 15. RIMPS Log (drivers/soc/qcom/rimps_log.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/rimps_log.c",
        "/* COS17_R4_RIMPS_LOG_FIX */",
        "rimps_log.c fix init/remove ordering, rem_len reset, rx buffer leak/MMIO read, num_resources==0",
        [
            (
                "\t\t} while (buf_size > 0);\n"
                "out:\n",
                "\t\t} while (buf_size > 0); /* COS17_R4_RIMPS_LOG_FIX */\n"
                "\t\tinfo->rem_len = 0;\n"
                "out:\n",
            ),
            (
                "\tif (info->sync_mode == log_id) {\n"
                "\t\tmarker = *(u32 *)(info->rmem)->start;\n"
                "\t\tif ((marker & LOG_ID_MARKER_MASK) != LOG_ID_MARKER) {\n"
                "\t\t\tpr_err(\"%s: Log signature incorrect\\n\", __func__);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tinfo->rmem_idx = ((marker >> LOG_ID_MARKER_SHIFT)\n"
                "\t\t\t\t\t& LOG_ID_MASK);\n"
                "\t\tif (info->rmem_idx >= info->num_bufs) {\n"
                "\t\t\tdev_err(dev, \"wrong index id dropping\\n\");\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tif (info->rmem_idx == 0) {\n"
                "\t\t\tsize_adj = SIZE_ADJUST;\n"
                "\t\t\tsrc_offset = SRC_OFFSET;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\trmem = info->rmem + info->rmem_idx;\n"
                "\trmem_size = rmem->size - size_adj;\n",
                "\tif (info->sync_mode == log_id) {\n"
                "\t\tmarker = readl_relaxed(info->rmem->start);\n"
                "\t\tif ((marker & LOG_ID_MARKER_MASK) != LOG_ID_MARKER) {\n"
                "\t\t\tpr_err(\"%s: Log signature incorrect\\n\", __func__);\n"
                "\t\t\tgoto err_put_buf;\n"
                "\t\t}\n"
                "\t\tinfo->rmem_idx = ((marker >> LOG_ID_MARKER_SHIFT)\n"
                "\t\t\t\t\t& LOG_ID_MASK);\n"
                "\t\tif (info->rmem_idx >= info->num_bufs) {\n"
                "\t\t\tdev_err(dev, \"wrong index id dropping\\n\");\n"
                "\t\t\tgoto err_put_buf;\n"
                "\t\t}\n"
                "\t\tif (info->rmem_idx == 0) {\n"
                "\t\t\tsize_adj = SIZE_ADJUST;\n"
                "\t\t\tsrc_offset = SRC_OFFSET;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\trmem = info->rmem + info->rmem_idx;\n"
                "\tif (rmem->size <= size_adj) {\n"
                "err_put_buf:\n"
                "\t\tspin_lock_irqsave(&info->free_list_lock, flags);\n"
                "\t\tlist_add_tail(&buf_node->node, &free_buffers_list);\n"
                "\t\tspin_unlock_irqrestore(&info->free_list_lock, flags);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\trmem_size = rmem->size - size_adj;\n",
            ),
            (
                "\trmem = kcalloc(pdev->num_resources, sizeof(struct remote_mem),\n"
                "\t\t\tGFP_KERNEL);\n"
                "\tif (!rmem)\n"
                "\t\treturn -ENOMEM;\n",
                "\tif (!pdev->num_resources)\n"
                "\t\treturn -ENODEV;\n"
                "\trmem = kcalloc(pdev->num_resources, sizeof(struct remote_mem),\n"
                "\t\t\tGFP_KERNEL);\n"
                "\tif (!rmem)\n"
                "\t\treturn -ENOMEM;\n",
            ),
            (
                "\tinfo->ch = mbox_request_channel(cl, 0);\n"
                "\tif (IS_ERR(info->ch)) {\n"
                "\t\tret = PTR_ERR(info->ch);\n"
                "\t\tif (ret != -EPROBE_DEFER)\n"
                "\t\t\tdev_err(dev, \"Failed to request mbox info: %d\\n\", ret);\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\tinfo->ipc_log_ctxt = ipc_log_context_create(NUM_LOG_PAGES,\n"
                "\t\t\t\t\tdev_name(dev), 0);\n"
                "\tif (!info->ipc_log_ctxt) {\n"
                "\t\tdev_err(dev, \"failed to create log context\\n\");\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tdev_set_drvdata(dev, info);\n"
                "\tINIT_DEFERRABLE_WORK(&info->work, &rimps_log_work);\n"
                "\tspin_lock_init(&info->free_list_lock);\n"
                "\tspin_lock_init(&info->full_list_lock);\n"
                "\trimps_wq = create_freezable_workqueue(\"rimps_wq\");\n"
                "\tdev_info(dev, \"RIMPS logging initialized\\n\");\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "exit:\n"
                "\tkfree(info->rmem);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int rimps_log_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct rimps_log_info *info;\n"
                "\n"
                "\tinfo = dev_get_drvdata(&pdev->dev);\n"
                "\n"
                "\tmbox_free_channel(info->ch);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
                "\tinfo->ipc_log_ctxt = ipc_log_context_create(NUM_LOG_PAGES,\n"
                "\t\t\t\t\tdev_name(dev), 0);\n"
                "\tif (!info->ipc_log_ctxt) {\n"
                "\t\tdev_err(dev, \"failed to create log context\\n\");\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tdev_set_drvdata(dev, info);\n"
                "\tINIT_DEFERRABLE_WORK(&info->work, &rimps_log_work);\n"
                "\tspin_lock_init(&info->free_list_lock);\n"
                "\tspin_lock_init(&info->full_list_lock);\n"
                "\trimps_wq = create_freezable_workqueue(\"rimps_wq\");\n"
                "\tif (!rimps_wq) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err_ipc_log;\n"
                "\t}\n"
                "\n"
                "\tinfo->ch = mbox_request_channel(cl, 0);\n"
                "\tif (IS_ERR(info->ch)) {\n"
                "\t\tret = PTR_ERR(info->ch);\n"
                "\t\tif (ret != -EPROBE_DEFER)\n"
                "\t\t\tdev_err(dev, \"Failed to request mbox info: %d\\n\", ret);\n"
                "\t\tdestroy_workqueue(rimps_wq);\n"
                "\t\trimps_wq = NULL;\n"
                "\t\tgoto err_ipc_log;\n"
                "\t}\n"
                "\tdev_info(dev, \"RIMPS logging initialized\\n\");\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err_ipc_log:\n"
                "\tipc_log_context_destroy(info->ipc_log_ctxt);\n"
                "exit:\n"
                "\tkfree(info->rmem);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int rimps_log_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct rimps_log_info *info;\n"
                "\n"
                "\tinfo = dev_get_drvdata(&pdev->dev);\n"
                "\n"
                "\tmbox_free_channel(info->ch);\n"
                "\tcancel_delayed_work_sync(&info->work);\n"
                "\tif (rimps_wq) {\n"
                "\t\tdestroy_workqueue(rimps_wq);\n"
                "\t\trimps_wq = NULL;\n"
                "\t}\n"
                "\tipc_log_context_destroy(info->ipc_log_ctxt);\n"
                "\tkfree(info->rmem);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 16. RPMH RSC / RPMH / RPMHPD (rpmh-rsc.c, rpmh.c, rpmhpd.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/rpmh-rsc.c",
        "/* COS17_R4_RPMH_RSC_FIX */",
        "rpmh-rsc.c bound __rsc_drv array write",
        [
            (
                "\tdev_set_drvdata(&pdev->dev, drv);\n"
                "\t__rsc_drv[__rsc_count++] = drv;\n",
                "\tdev_set_drvdata(&pdev->dev, drv); /* COS17_R4_RPMH_RSC_FIX */\n"
                "\tif (__rsc_count < ARRAY_SIZE(__rsc_drv))\n"
                "\t\t__rsc_drv[__rsc_count++] = drv;\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/rpmh.c",
        "/* COS17_R4_RPMH_FIX */",
        "rpmh.c fix rpm_msg leak on async write error and NULL cmd guard in write_pdc_data",
        [
            (
                "\treturn __rpmh_write(dev, state, rpm_msg);\n",
                "\tret = __rpmh_write(dev, state, rpm_msg); /* COS17_R4_RPMH_FIX */\n"
                "\tif (ret)\n"
                "\t\tkfree(rpm_msg);\n"
                "\treturn ret;\n",
            ),
            (
                "\tif (!n || n > MAX_RPMH_PAYLOAD)\n"
                "\t\treturn -EINVAL;\n",
                "\tif (!cmd || !n || n > MAX_RPMH_PAYLOAD)\n"
                "\t\treturn -EINVAL;\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/rpmhpd.c",
        "/* COS17_R4_RPMHPD_FIX */",
        "rpmhpd.c guard level_count == 0 underflow in rpmhpd_set_performance_state",
        [
            (
                "\tmutex_lock(&rpmhpd_lock);\n"
                "\n"
                "\tfor (i = 0; i < pd->level_count; i++)\n",
                "\tmutex_lock(&rpmhpd_lock); /* COS17_R4_RPMHPD_FIX */\n"
                "\n"
                "\tif (!pd->level_count) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < pd->level_count; i++)\n",
            ),
        ],
    )

    # =========================================================================
    # 17. RQ Stats (drivers/soc/qcom/rq_stats.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/rq_stats.c",
        "/* COS17_R4_RQ_STATS_FIX */",
        "rq_stats.c fix rq_wq NULL deref and kobj UAF on init failure",
        [
            (
                "\terr = sysfs_create_group(rq_info.kobj, rq_info.attr_group);\n"
                "\tif (err)\n"
                "\t\tkobject_put(rq_info.kobj);\n"
                "\telse\n",
                "\terr = sysfs_create_group(rq_info.kobj, rq_info.attr_group); /* COS17_R4_RQ_STATS_FIX */\n"
                "\tif (err) {\n"
                "\t\tkobject_put(rq_info.kobj);\n"
                "\t\trq_info.kobj = NULL;\n"
                "\t} else\n",
            ),
            (
                "\trq_wq = create_singlethread_workqueue(\"rq_stats\");\n"
                "\tWARN_ON(!rq_wq);\n"
                "\tINIT_WORK(&rq_info.def_timer_work, def_work_fn);\n"
                "\tspin_lock_init(&rq_lock);\n"
                "\trq_info.def_timer_jiffies = DEFAULT_DEF_TIMER_JIFFIES;\n"
                "\trq_info.def_timer_last_jiffy = 0;\n"
                "\tret = init_rq_attribs();\n"
                "\n"
                "\trq_info.init = 1;\n"
                "\n"
                "\treturn ret;\n",
                "\trq_wq = create_singlethread_workqueue(\"rq_stats\");\n"
                "\tif (WARN_ON(!rq_wq))\n"
                "\t\treturn -ENOMEM;\n"
                "\tINIT_WORK(&rq_info.def_timer_work, def_work_fn);\n"
                "\tspin_lock_init(&rq_lock);\n"
                "\trq_info.def_timer_jiffies = DEFAULT_DEF_TIMER_JIFFIES;\n"
                "\trq_info.def_timer_last_jiffy = 0;\n"
                "\tret = init_rq_attribs();\n"
                "\tif (ret) {\n"
                "\t\tdestroy_workqueue(rq_wq);\n"
                "\t\trq_wq = NULL;\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\trq_info.init = 1;\n"
                "\n"
                "\treturn 0;\n",
            ),
        ],
    )

    # =========================================================================
    # 18. Secure Buffer (drivers/soc/qcom/secure_buffer.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/secure_buffer.c",
        "/* COS17_R4_SECURE_BUF_FIX */",
        "secure_buffer.c fix div-by-zero in trace and negative nelems wrap",
        [
            (
                "\t/* Ensure allocated size is less than PAGE_ALLOC_COSTLY_ORDER */\n"
                "\tsize = nelements * sizeof(*dest_info);\n",
                "\t/* Ensure allocated size is less than PAGE_ALLOC_COSTLY_ORDER */\n"
                "\tif (nelements <= 0) /* COS17_R4_SECURE_BUF_FIX */\n"
                "\t\treturn NULL;\n"
                "\tsize = (size_t)nelements * sizeof(*dest_info);\n",
            ),
            (
                "\ttrace_hyp_assign_end(total_delta, div64_u64(total_delta, i));\n",
                "\ttrace_hyp_assign_end(total_delta, i ? div64_u64(total_delta, i) : 0);\n",
            ),
            (
                "\tif (!table || !table->sgl || !source_vm_list || !source_nelems ||\n"
                "\t    !dest_vmids || !dest_perms || !dest_nelems || !table->nents)\n"
                "\t\treturn -EINVAL;\n",
                "\tif (!table || !table->sgl || !source_vm_list || source_nelems <= 0 ||\n"
                "\t    !dest_vmids || !dest_perms || dest_nelems <= 0 || !table->nents)\n"
                "\t\treturn -EINVAL;\n",
            ),
        ],
    )

    # =========================================================================
    # 19. Service Notifier (drivers/soc/qcom/service-notifier.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/service-notifier.c",
        "/* COS17_R4_SVC_NOTIF_FIX */",
        "service-notifier.c fix IS_ERR/UAF on multi-client unregister, send_ind_ack lock race, exit SSR UAF, pd_restart lock",
        [
            (
                "\tservice_notif = _find_service_info(data->service_path);\n"
                "\tif (!service_notif)\n"
                "\t\tgoto out;\n"
                "\tif ((int)ind_info->curr_state < QMI_STATE_MIN_VAL ||\n"
                "\t\t(int)ind_info->curr_state > QMI_STATE_MAX_VAL)\n"
                "\t\tpr_err(\"Unexpected indication notification state %d\\n\",\n"
                "\t\t\tind_info->curr_state);\n"
                "\telse {\n"
                "\t\tmutex_lock(&notif_add_lock);\n"
                "\t\tmutex_lock(&service_list_lock);\n"
                "\t\trc = service_notif_queue_notification(service_notif,\n"
                "\t\t\tind_info->curr_state, &state);\n"
                "\t\tif (rc & NOTIFY_STOP_MASK)\n"
                "\t\t\tpr_err(\"Notifier callback aborted for %s with error %d\\n\",\n"
                "\t\t\t\tdata->service_path, rc);\n"
                "\t\tservice_notif->curr_state = ind_info->curr_state;\n"
                "\t\tmutex_unlock(&service_list_lock);\n"
                "\t\tmutex_unlock(&notif_add_lock);\n"
                "\t}\n",
                "\tmutex_lock(&notif_add_lock); /* COS17_R4_SVC_NOTIF_FIX */\n"
                "\tservice_notif = _find_service_info(data->service_path);\n"
                "\tif (!service_notif) {\n"
                "\t\tmutex_unlock(&notif_add_lock);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\tif ((int)ind_info->curr_state < QMI_STATE_MIN_VAL ||\n"
                "\t\t(int)ind_info->curr_state > QMI_STATE_MAX_VAL)\n"
                "\t\tpr_err(\"Unexpected indication notification state %d\\n\",\n"
                "\t\t\tind_info->curr_state);\n"
                "\telse {\n"
                "\t\tmutex_lock(&service_list_lock);\n"
                "\t\trc = service_notif_queue_notification(service_notif,\n"
                "\t\t\tind_info->curr_state, &state);\n"
                "\t\tif (rc & NOTIFY_STOP_MASK)\n"
                "\t\t\tpr_err(\"Notifier callback aborted for %s with error %d\\n\",\n"
                "\t\t\t\tdata->service_path, rc);\n"
                "\t\tservice_notif->curr_state = ind_info->curr_state;\n"
                "\t\tmutex_unlock(&service_list_lock);\n"
                "\t}\n"
                "\tmutex_unlock(&notif_add_lock);\n",
            ),
            (
                "\tlist_for_each_entry(tmp, &qmi_client_list, list) {\n"
                "\t\tif (tmp->instance_id == instance_id && !strcmp\n"
                "\t\t\t\t(tmp->service_path, service_path)) {\n"
                "\t\t\tif (tmp->service_connected) {\n"
                "\t\t\t\tpr_info(\"Restarting service %s, instance-id %d\\n\",\n"
                "\t\t\t\t\t\tservice_path, instance_id);\n"
                "\t\t\t\trc = send_pd_restart_req(service_path, tmp);\n"
                "\t\t\t} else\n"
                "\t\t\t\tpr_info(\"Service %s is not connected\\n\",\n"
                "\t\t\t\t\t\t\tservice_path);\n"
                "\t\t}\n"
                "\t}\n",
                "\tmutex_lock(&qmi_list_lock);\n"
                "\tlist_for_each_entry(tmp, &qmi_client_list, list) {\n"
                "\t\tif (tmp->instance_id == instance_id && !strcmp\n"
                "\t\t\t\t(tmp->service_path, service_path)) {\n"
                "\t\t\tif (tmp->service_connected) {\n"
                "\t\t\t\tpr_info(\"Restarting service %s, instance-id %d\\n\",\n"
                "\t\t\t\t\t\tservice_path, instance_id);\n"
                "\t\t\t\trc = send_pd_restart_req(service_path, tmp);\n"
                "\t\t\t} else\n"
                "\t\t\t\tpr_info(\"Service %s is not connected\\n\",\n"
                "\t\t\t\t\t\t\tservice_path);\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&qmi_list_lock);\n",
            ),
            (
                "static void remove_service_notif(struct service_notif_info *service_notif)\n"
                "{\n"
                "\tmutex_lock(&service_list_lock);\n"
                "\tlist_del(&service_notif->list);\n"
                "\tmutex_unlock(&service_list_lock);\n"
                "\n"
                "\tkfree(service_notif);\n"
                "}\n"
                "\n"
                "/* service_notif_unregister_notifier() - Unregister a notifier for a service.\n"
                " * service_notif_handle - The notifier handler that was provided by the\n"
                " *\t\t\t  service_notif_register_notifier function when the\n"
                " *\t\t\t  client registered for notifications.\n"
                " * nb - The notifier block that was previously used during the registration.\n"
                " */\n"
                "int service_notif_unregister_notifier(void *service_notif_handle,\n"
                "\t\t\t\t\tstruct notifier_block *nb)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct service_notif_info *service_notif;\n"
                "\n"
                "\tif (!service_notif_handle || !nb)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tservice_notif = (struct service_notif_info *)service_notif_handle;\n"
                "\tif (!service_notif)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = srcu_notifier_chain_unregister(\n"
                "\t\t\t\t&service_notif->service_notif_rcvr_list, nb);\n"
                "\n"
                "\tif (!ret)\n"
                "\t\tremove_service_notif(service_notif);\n"
                "\n"
                "\treturn ret;\n"
                "}\n",
                "static void remove_service_notif(struct service_notif_info *service_notif)\n"
                "{\n"
                "\tmutex_lock(&service_list_lock);\n"
                "\tlist_del(&service_notif->list);\n"
                "\tmutex_unlock(&service_list_lock);\n"
                "\n"
                "\tsrcu_cleanup_notifier_head(&service_notif->service_notif_rcvr_list);\n"
                "\tkfree(service_notif);\n"
                "}\n"
                "\n"
                "/* service_notif_unregister_notifier() - Unregister a notifier for a service.\n"
                " * service_notif_handle - The notifier handler that was provided by the\n"
                " *\t\t\t  service_notif_register_notifier function when the\n"
                " *\t\t\t  client registered for notifications.\n"
                " * nb - The notifier block that was previously used during the registration.\n"
                " */\n"
                "int service_notif_unregister_notifier(void *service_notif_handle,\n"
                "\t\t\t\t\tstruct notifier_block *nb)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct service_notif_info *service_notif;\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(service_notif_handle) || !nb)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tservice_notif = (struct service_notif_info *)service_notif_handle;\n"
                "\n"
                "\tmutex_lock(&notif_add_lock);\n"
                "\tret = srcu_notifier_chain_unregister(\n"
                "\t\t\t\t&service_notif->service_notif_rcvr_list, nb);\n"
                "\tif (!ret && !rcu_access_pointer(service_notif->service_notif_rcvr_list.head))\n"
                "\t\tremove_service_notif(service_notif);\n"
                "\tmutex_unlock(&notif_add_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n",
            ),
            (
                "\t\tlist_del(&qmi_data->list);\n"
                "\n"
                "\t\tqmi_handle_release(&qmi_data->clnt_handle);\n",
                "\t\tlist_del(&qmi_data->list);\n"
                "\n"
                "\t\tif (!IS_ERR_OR_NULL(qmi_data->ssr_handle))\n"
                "\t\t\tsubsys_notif_unregister_notifier(qmi_data->ssr_handle,\n"
                "\t\t\t\t\t\t\t &qmi_data->ssr_notifier);\n"
                "\n"
                "\t\tqmi_handle_release(&qmi_data->clnt_handle);\n",
            ),
        ],
    )

    # =========================================================================
    # 20. SMEM / SMP2P / SMP2P Sleepstate (smem.c, smp2p.c, smp2p_sleepstate.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/smem.c",
        "/* COS17_R4_SMEM_FIX */",
        "smem.c fix NULL __smem, ERR_PTR socinfo remove, and ptable num_entries OOB",
        [
            (
                "phys_addr_t qcom_smem_virt_to_phys(void *p)\n"
                "{\n"
                "\tunsigned i;\n"
                "\n"
                "\tfor (i = 0; i < __smem->num_regions; i++) {\n",
                "phys_addr_t qcom_smem_virt_to_phys(void *p)\n"
                "{\n"
                "\tunsigned i;\n"
                "\n"
                "\tif (!__smem) /* COS17_R4_SMEM_FIX */\n"
                "\t\treturn 0;\n"
                "\n"
                "\tfor (i = 0; i < __smem->num_regions; i++) {\n",
            ),
            (
                "\tinfo = (struct smem_info *)&ptable->entry[le32_to_cpu(ptable->num_entries)];\n",
                "\tif (le32_to_cpu(ptable->num_entries) >\n"
                "\t    (SZ_4K - sizeof(*ptable) - sizeof(*info)) / sizeof(ptable->entry[0]))\n"
                "\t\treturn SMEM_ITEM_COUNT;\n"
                "\tinfo = (struct smem_info *)&ptable->entry[le32_to_cpu(ptable->num_entries)];\n",
            ),
            (
                "\tfor (i = 0; i < le32_to_cpu(ptable->num_entries); i++) {\n"
                "\t\tentry = &ptable->entry[i];\n"
                "\t\tif (!le32_to_cpu(entry->offset))\n"
                "\t\t\tcontinue;\n"
                "\t\tif (!le32_to_cpu(entry->size))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (le16_to_cpu(entry->host0) != SMEM_GLOBAL_HOST)\n",
                "\tif (le32_to_cpu(ptable->num_entries) >\n"
                "\t    (SZ_4K - sizeof(*ptable)) / sizeof(ptable->entry[0]))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfor (i = 0; i < le32_to_cpu(ptable->num_entries); i++) {\n"
                "\t\tentry = &ptable->entry[i];\n"
                "\t\tif (!le32_to_cpu(entry->offset))\n"
                "\t\t\tcontinue;\n"
                "\t\tif (!le32_to_cpu(entry->size))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (le16_to_cpu(entry->host0) != SMEM_GLOBAL_HOST)\n",
            ),
            (
                "\tfor (i = 0; i < le32_to_cpu(ptable->num_entries); i++) {\n"
                "\t\tentry = &ptable->entry[i];\n"
                "\t\tif (!le32_to_cpu(entry->offset))\n"
                "\t\t\tcontinue;\n"
                "\t\tif (!le32_to_cpu(entry->size))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\thost0 = le16_to_cpu(entry->host0);\n",
                "\tif (le32_to_cpu(ptable->num_entries) >\n"
                "\t    (SZ_4K - sizeof(*ptable)) / sizeof(ptable->entry[0]))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfor (i = 0; i < le32_to_cpu(ptable->num_entries); i++) {\n"
                "\t\tentry = &ptable->entry[i];\n"
                "\t\tif (!le32_to_cpu(entry->offset))\n"
                "\t\t\tcontinue;\n"
                "\t\tif (!le32_to_cpu(entry->size))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\thost0 = le16_to_cpu(entry->host0);\n",
            ),
            (
                "static int qcom_smem_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tplatform_device_unregister(__smem->socinfo);\n",
                "static int qcom_smem_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tif (!__smem)\n"
                "\t\treturn 0;\n"
                "\tif (!IS_ERR_OR_NULL(__smem->socinfo))\n"
                "\t\tplatform_device_unregister(__smem->socinfo);\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/smp2p.c",
        "/* COS17_R4_SMP2P_FIX */",
        "smp2p.c fix outbound entry SMEM OOB, remove IRQ UAF, and restore error unwind",
        [
            (
                "\t/* Allocate an entry from the smem item */\n"
                "\tstrlcpy(buf, entry->name, SMP2P_MAX_ENTRY_NAME);\n",
                "\tif (out->valid_entries >= SMP2P_MAX_ENTRY) /* COS17_R4_SMP2P_FIX */\n"
                "\t\treturn -ENOSPC;\n"
                "\n"
                "\t/* Allocate an entry from the smem item */\n"
                "\tstrlcpy(buf, entry->name, SMP2P_MAX_ENTRY_NAME);\n",
            ),
            (
                "\twakeup_source_unregister(smp2p->ws);\n"
                "\n"
                "\tlist_for_each_entry_safe(entry, next_entry, &smp2p->inbound, node) {\n",
                "\tdisable_irq_wake(smp2p->irq);\n"
                "\tdevm_free_irq(&pdev->dev, smp2p->irq, smp2p);\n"
                "\twakeup_source_unregister(smp2p->ws);\n"
                "\n"
                "\tlist_for_each_entry_safe(entry, next_entry, &smp2p->inbound, node) {\n",
            ),
            (
                "\tsmp2p->ws = wakeup_source_register(&pdev->dev, \"smp2p\");\n"
                "\tenable_irq_wake(smp2p->irq);\n"
                "\t/* Kick the outgoing edge after allocating entries */\n"
                "\tqcom_smp2p_kick(smp2p);\n"
                "\treturn ret;\n"
                "\n"
                "rel_entry:\n"
                "\tkfree(entry);\n"
                "\n"
                "print_err:\n",
                "\tsmp2p->ws = wakeup_source_register(&pdev->dev, \"smp2p\");\n"
                "\tif (!smp2p->ws) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto unwind_outbound;\n"
                "\t}\n"
                "\tenable_irq_wake(smp2p->irq);\n"
                "\t/* Kick the outgoing edge after allocating entries */\n"
                "\tqcom_smp2p_kick(smp2p);\n"
                "\treturn ret;\n"
                "\n"
                "rel_entry:\n"
                "\tkfree(entry);\n"
                "unwind_outbound:\n"
                "\t{\n"
                "\t\tstruct smp2p_entry *next_entry;\n"
                "\n"
                "\t\tlist_for_each_entry_safe(entry, next_entry, &smp2p->outbound, node) {\n"
                "\t\t\tlist_del(&entry->node);\n"
                "\t\t\tqcom_smem_state_unregister(entry->state);\n"
                "\t\t\tkfree(entry);\n"
                "\t\t}\n"
                "\t}\n"
                "print_err:\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/smp2p_sleepstate.c",
        "/* COS17_R4_SMP2P_SLEEPSTATE_FIX */",
        "smp2p_sleepstate.c fix unreachable goto err_ws and post-unregister __pm_relax UAF",
        [
            (
                "\tnotify_ws = wakeup_source_register(&pdev->dev, \"smp2p-sleepstate\");\n"
                "\tif (!notify_ws) {\n"
                "\t\treturn -ENOMEM;\n"
                "\t\tgoto err_ws;\n"
                "\t}\n",
                "\tnotify_ws = wakeup_source_register(&pdev->dev, \"smp2p-sleepstate\"); /* COS17_R4_SMP2P_SLEEPSTATE_FIX */\n"
                "\tif (!notify_ws) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err_ws;\n"
                "\t}\n",
            ),
            (
                "err:\n"
                "\twakeup_source_unregister(notify_ws);\n"
                "\t__pm_relax(notify_ws);\n"
                "err_ws:\n"
                "\tunregister_pm_notifier(&sleepstate_pm_nb);\n"
                "\treturn ret;\n",
                "err:\n"
                "\twakeup_source_unregister(notify_ws);\n"
                "\tnotify_ws = NULL;\n"
                "err_ws:\n"
                "\tunregister_pm_notifier(&sleepstate_pm_nb);\n"
                "\tqcom_smem_state_put(state);\n"
                "\treturn ret;\n",
            ),
        ],
    )

    # =========================================================================
    # 21. SoC Sleep Stats & Socinfo (soc_sleep_stats.c, socinfo.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/soc_sleep_stats.c",
        "/* COS17_R4_SOC_SLEEP_STATS_FIX */",
        "soc_sleep_stats.c fix PTR_ERR(NULL)==0, early sysfs NULL reg deref, and kobj leak",
        [
            (
                "\treturn sysfs_create_file(drv->kobj, &drv->ka.attr);\n",
                "\t{\n"
                "\t\tint ret = sysfs_create_file(drv->kobj, &drv->ka.attr); /* COS17_R4_SOC_SLEEP_STATS_FIX */\n"
                "\n"
                "\t\tif (ret) {\n"
                "\t\t\tkobject_put(drv->kobj);\n"
                "\t\t\tdrv->kobj = NULL;\n"
                "\t\t}\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "\tres = platform_get_resource(pdev, IORESOURCE_MEM, 0);\n"
                "\tif (!res)\n"
                "\t\treturn PTR_ERR(res);\n",
                "\tres = platform_get_resource(pdev, IORESOURCE_MEM, 0);\n"
                "\tif (!res)\n"
                "\t\treturn -ENODEV;\n",
            ),
            (
                "\tret = soc_sleep_stats_create_sysfs(pdev, drv);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"Failed to create sysfs interface\\n\");\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tdrv->reg = devm_ioremap(&pdev->dev, drv->stats_base, drv->stats_size);\n"
                "\tif (!drv->reg) {\n"
                "\t\tpr_err(\"ioremap failed\\n\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
                "\tdrv->reg = devm_ioremap(&pdev->dev, drv->stats_base, drv->stats_size);\n"
                "\tif (!drv->reg) {\n"
                "\t\tpr_err(\"ioremap failed\\n\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tret = soc_sleep_stats_create_sysfs(pdev, drv);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"Failed to create sysfs interface\\n\");\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/socinfo.c",
        "/* COS17_R4_SOCINFO_FIX */",
        "socinfo.c fix hw_platform OOB, SMEM image table size/scnprintf, duplicate kasprintf leak, dangling globals",
        [
            (
                "\thw_type = socinfo_get_platform_type();\n"
                "\n"
                "\treturn snprintf(buf, PAGE_SIZE, \"%-.32s\\n\",\n"
                "\t\t\thw_platform[hw_type]);\n",
                "\thw_type = socinfo_get_platform_type(); /* COS17_R4_SOCINFO_FIX */\n"
                "\tif (hw_type >= ARRAY_SIZE(hw_platform) || !hw_platform[hw_type])\n"
                "\t\thw_type = HW_PLATFORM_UNKNOWN;\n"
                "\n"
                "\treturn scnprintf(buf, PAGE_SIZE, \"%-.32s\\n\",\n"
                "\t\t\thw_platform[hw_type]);\n",
            ),
            (
                "static char *socinfo_get_image_version_base_address(void)\n"
                "{\n"
                "\tsize_t size;\n"
                "\n"
                "\treturn qcom_smem_get(QCOM_SMEM_HOST_ANY, SMEM_IMAGE_VERSION_TABLE,\n"
                "\t\t\t&size);\n"
                "}\n",
                "static char *socinfo_get_image_version_base_address(void)\n"
                "{\n"
                "\tsize_t size = 0;\n"
                "\tchar *addr = qcom_smem_get(QCOM_SMEM_HOST_ANY, SMEM_IMAGE_VERSION_TABLE,\n"
                "\t\t\t&size);\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(addr) || size < SMEM_IMAGE_VERSION_SIZE)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\treturn addr;\n"
                "}\n",
            ),
            (
                "\treturn snprintf(buf, SMEM_IMAGE_VERSION_NAME_SIZE, \"%-.75s\\n\",\n"
                "\t\t\tstring_address);\n",
                "\treturn scnprintf(buf, SMEM_IMAGE_VERSION_NAME_SIZE, \"%-.75s\\n\",\n"
                "\t\t\tstring_address);\n",
            ),
            (
                "\treturn snprintf(buf, SMEM_IMAGE_VERSION_VARIANT_SIZE, \"%-.20s\\n\",\n"
                "\t\t\tstring_address);\n",
                "\treturn scnprintf(buf, SMEM_IMAGE_VERSION_VARIANT_SIZE, \"%-.20s\\n\",\n"
                "\t\t\tstring_address);\n",
            ),
            (
                "\treturn snprintf(buf, SMEM_IMAGE_VERSION_OEM_SIZE, \"%-.33s\\n\",\n"
                "\t\t\tstring_address);\n",
                "\treturn scnprintf(buf, SMEM_IMAGE_VERSION_OEM_SIZE, \"%-.33s\\n\",\n"
                "\t\t\tstring_address);\n",
            ),
            (
                "\tqs->attr.revision = devm_kasprintf(&pdev->dev, GFP_KERNEL, \"%u.%u\",\n"
                "\t\t\t\t\t   SOCINFO_MAJOR(le32_to_cpu(info->ver)),\n"
                "\t\t\t\t\t   SOCINFO_MINOR(le32_to_cpu(info->ver)));\n"
                "\tqs->attr.soc_id = kasprintf(GFP_KERNEL, \"%d\", socinfo_get_id());\n",
                "\tqs->attr.revision = devm_kasprintf(&pdev->dev, GFP_KERNEL, \"%u.%u\",\n"
                "\t\t\t\t\t   SOCINFO_MAJOR(le32_to_cpu(info->ver)),\n"
                "\t\t\t\t\t   SOCINFO_MINOR(le32_to_cpu(info->ver)));\n",
            ),
            (
                "\tqs->soc_dev = soc_device_register(&qs->attr);\n"
                "\tif (IS_ERR(qs->soc_dev))\n"
                "\t\treturn PTR_ERR(qs->soc_dev);\n",
                "\tqs->soc_dev = soc_device_register(&qs->attr);\n"
                "\tif (IS_ERR(qs->soc_dev)) {\n"
                "\t\tqsocinfo = NULL;\n"
                "\t\tsku = NULL;\n"
                "\t\treturn PTR_ERR(qs->soc_dev);\n"
                "\t}\n",
            ),
            (
                "\tsoc_device_unregister(qs->soc_dev);\n"
                "\n"
                "\treturn 0;\n",
                "\tsoc_device_unregister(qs->soc_dev);\n"
                "\tqsocinfo = NULL;\n"
                "\tsku = NULL;\n"
                "\n"
                "\treturn 0;\n",
            ),
        ],
    )

    # =========================================================================
    # 22. SPSS Utils (drivers/soc/qcom/spss_utils.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/spss_utils.c",
        "/* COS17_R4_SPSS_UTILS_FIX */",
        "spss_utils.c fix probe init order/unwind, remove inverted check/cdev_del, ioctl -EFAULT, CMAC target, timeout overflow",
        [
            (
                "\t\tjiffies = msecs_to_jiffies(timeout_sec*1000);\n",
                "\t\tjiffies = msecs_to_jiffies(min_t(u32, timeout_sec, /* COS17_R4_SPSS_UTILS_FIX */\n"
                "\t\t\t\t\t\t UINT_MAX / 1000) * 1000);\n",
            ),
            (
                "\t\tif (copy_from_user(data, (void __user *)arg, size)) {\n"
                "\t\t\tpr_err(\"copy_from_user() failed, cmd [0x%x]\\n\",\n"
                "\t\t\t\tcmd, size);\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n",
                "\t\tif (copy_from_user(data, (void __user *)arg, size)) {\n"
                "\t\t\tpr_err(\"copy_from_user() failed, cmd [0x%x]\\n\",\n"
                "\t\t\t\tcmd);\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n",
            ),
            (
                "\t\tret = copy_to_user((void __user *)arg, data, size);\n"
                "\t\tif (ret) {\n"
                "\t\t\tpr_err(\"cmd [0x%x] copy_to_user failed - %d\\n\", cmd, ret);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\n"
                "\t\tbreak;\n"
                "\n"
                "\tcase SPSS_IOC_SIGNAL_EVENT:\n",
                "\t\tret = copy_to_user((void __user *)arg, data, size);\n"
                "\t\tif (ret) {\n"
                "\t\t\tpr_err(\"cmd [0x%x] copy_to_user failed - %d\\n\", cmd, ret);\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n"
                "\n"
                "\t\tbreak;\n"
                "\n"
                "\tcase SPSS_IOC_SIGNAL_EVENT:\n",
            ),
            (
                "\t\tret = copy_to_user((void __user *)arg, data, size);\n"
                "\t\tif (ret) {\n"
                "\t\t\tpr_err(\"cmd [0x%x] copy_to_user failed - %d\\n\", cmd, ret);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\n"
                "\tcase SPSS_IOC_IS_EVENT_SIGNALED:\n",
                "\t\tret = copy_to_user((void __user *)arg, data, size);\n"
                "\t\tif (ret) {\n"
                "\t\t\tpr_err(\"cmd [0x%x] copy_to_user failed - %d\\n\", cmd, ret);\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\n"
                "\tcase SPSS_IOC_IS_EVENT_SIGNALED:\n",
            ),
            (
                "\t\tret = copy_to_user((void __user *)arg, data, size);\n"
                "\t\tif (ret) {\n"
                "\t\t\tpr_err(\"cmd [0x%x] copy_to_user failed - %d\\n\", cmd, ret);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\n"
                "\t\tbreak;\n"
                "\n"
                "\tcase SPSS_IOC_SET_SSR_STATE:\n",
                "\t\tret = copy_to_user((void __user *)arg, data, size);\n"
                "\t\tif (ret) {\n"
                "\t\t\tpr_err(\"cmd [0x%x] copy_to_user failed - %d\\n\", cmd, ret);\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n"
                "\n"
                "\t\tbreak;\n"
                "\n"
                "\tcase SPSS_IOC_SET_SSR_STATE:\n",
            ),
            (
                "\tret = alloc_chrdev_region(&spss_utils_dev->device_no, baseminor, count,\n"
                "\t\t\t\t DEVICE_NAME);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"alloc_chrdev_region failed %d\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\tret = alloc_chrdev_region(&spss_utils_dev->device_no, baseminor, count,\n"
                "\t\t\t\t DEVICE_NAME);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"alloc_chrdev_region failed %d\\n\", ret);\n"
                "\t\tkfree(spss_utils_dev->cdev);\n"
                "\t\tspss_utils_dev->cdev = NULL;\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "exit_unreg_chrdev_region:\n"
                "\tunregister_chrdev_region(spss_utils_dev->device_no, 1);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static void spss_utils_destroy_chardev(void)\n"
                "{\n"
                "\tdevice_destroy(spss_utils_dev->driver_class, spss_utils_dev->device_no);\n"
                "\tclass_destroy(spss_utils_dev->driver_class);\n"
                "\tunregister_chrdev_region(spss_utils_dev->device_no, 1);\n"
                "}\n",
                "exit_unreg_chrdev_region:\n"
                "\tunregister_chrdev_region(spss_utils_dev->device_no, 1);\n"
                "\tkfree(spss_utils_dev->cdev);\n"
                "\tspss_utils_dev->cdev = NULL;\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static void spss_utils_destroy_chardev(void)\n"
                "{\n"
                "\tif (spss_utils_dev->cdev) {\n"
                "\t\tcdev_del(spss_utils_dev->cdev);\n"
                "\t\tkfree(spss_utils_dev->cdev);\n"
                "\t\tspss_utils_dev->cdev = NULL;\n"
                "\t}\n"
                "\tdevice_destroy(spss_utils_dev->driver_class, spss_utils_dev->device_no);\n"
                "\tclass_destroy(spss_utils_dev->driver_class);\n"
                "\tunregister_chrdev_region(spss_utils_dev->device_no, 1);\n"
                "}\n",
            ),
            (
                "\t/* get pbl fw cmac from ddr */\n"
                "\tfor (i = 0; i < CMAC_SIZE_IN_DWORDS; i++) {\n"
                "\t\tval = readl_relaxed(reg);\n"
                "\t\tcalc_fw_cmac[i] = val;\n"
                "\t\treg += sizeof(u32);\n"
                "\t}\n",
                "\t/* get pbl fw cmac from ddr */\n"
                "\tfor (i = 0; i < CMAC_SIZE_IN_DWORDS; i++) {\n"
                "\t\tval = readl_relaxed(reg);\n"
                "\t\tcmac[i] = val;\n"
                "\t\treg += sizeof(u32);\n"
                "\t}\n",
            ),
            (
                "\tspss_utils_dev = kzalloc(sizeof(*spss_utils_dev), GFP_KERNEL);\n"
                "\tif (spss_utils_dev == NULL)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tret = spss_utils_create_chardev(dev);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tret = spss_create_sysfs(dev);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tiar_nb = kzalloc(sizeof(*iar_nb), GFP_KERNEL);\n"
                "\tif (!iar_nb)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tiar_nb->notifier_call = spss_utils_pil_callback;\n"
                "\n"
                "\tiar_notif_handle = subsys_notif_register_notifier(\"spss\", iar_nb);\n"
                "\tif (IS_ERR_OR_NULL(iar_notif_handle)) {\n"
                "\t\tpr_err(\"register fail for IAR notifier\\n\");\n"
                "\t\tkfree(iar_nb);\n"
                "\t\tiar_notif_handle = NULL;\n"
                "\t\tiar_nb = NULL;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0 ; i < SPSS_NUM_EVENTS; i++) {\n"
                "\t\tinit_completion(&spss_events[i]);\n"
                "\t\tspss_events_signaled[i] = false;\n"
                "\t}\n"
                "\tmutex_init(&event_lock);\n",
                "\tspss_utils_dev = kzalloc(sizeof(*spss_utils_dev), GFP_KERNEL);\n"
                "\tif (spss_utils_dev == NULL)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tfor (i = 0 ; i < SPSS_NUM_EVENTS; i++) {\n"
                "\t\tinit_completion(&spss_events[i]);\n"
                "\t\tspss_events_signaled[i] = false;\n"
                "\t}\n"
                "\tmutex_init(&event_lock);\n"
                "\n"
                "\tret = spss_utils_create_chardev(dev);\n"
                "\tif (ret < 0) {\n"
                "\t\tkfree(spss_utils_dev);\n"
                "\t\tspss_utils_dev = NULL;\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tret = spss_create_sysfs(dev);\n"
                "\tif (ret < 0) {\n"
                "\t\tspss_utils_destroy_chardev();\n"
                "\t\tkfree(spss_utils_dev);\n"
                "\t\tspss_utils_dev = NULL;\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tiar_nb = kzalloc(sizeof(*iar_nb), GFP_KERNEL);\n"
                "\tif (!iar_nb) {\n"
                "\t\tspss_destroy_sysfs(dev);\n"
                "\t\tspss_utils_destroy_chardev();\n"
                "\t\tkfree(spss_utils_dev);\n"
                "\t\tspss_utils_dev = NULL;\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tiar_nb->notifier_call = spss_utils_pil_callback;\n"
                "\n"
                "\tiar_notif_handle = subsys_notif_register_notifier(\"spss\", iar_nb);\n"
                "\tif (IS_ERR_OR_NULL(iar_notif_handle)) {\n"
                "\t\tpr_err(\"register fail for IAR notifier\\n\");\n"
                "\t\tkfree(iar_nb);\n"
                "\t\tiar_notif_handle = NULL;\n"
                "\t\tiar_nb = NULL;\n"
                "\t}\n",
            ),
            (
                "\tif (!iar_notif_handle && !iar_nb)\n"
                "\t\tsubsys_notif_unregister_notifier(iar_notif_handle, iar_nb);\n",
                "\tif (!IS_ERR_OR_NULL(iar_notif_handle) && iar_nb)\n"
                "\t\tsubsys_notif_unregister_notifier(iar_notif_handle, iar_nb);\n",
            ),
        ],
    )

    # =========================================================================
    # 23. Subsystem Notifier & Sysmon Stats (subsystem_notif.c, sysmon_subsystem_stats.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/subsystem_notif.c",
        "/* COS17_R4_SUBSYS_NOTIF_FIX */",
        "subsystem_notif.c guard NULL subsys_name and IS_ERR_OR_NULL handles across public APIs",
        [
            (
                "static struct subsys_notif_info *_notif_find_subsys(const char *subsys_name)\n"
                "{\n"
                "\tstruct subsys_notif_info *subsys;\n"
                "\n"
                "\tmutex_lock(&notif_lock);\n",
                "static struct subsys_notif_info *_notif_find_subsys(const char *subsys_name)\n"
                "{\n"
                "\tstruct subsys_notif_info *subsys;\n"
                "\n"
                "\tif (!subsys_name) /* COS17_R4_SUBSYS_NOTIF_FIX */\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tmutex_lock(&notif_lock);\n",
            ),
            (
                "void *subsys_notif_register_notifier(\n"
                "\t\t\tconst char *subsys_name, struct notifier_block *nb)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct subsys_notif_info *subsys = _notif_find_subsys(subsys_name);\n"
                "\n"
                "\tif (!subsys) {\n"
                "\n"
                "\t\t/* Possible first time reference to this subsystem. Add it. */\n"
                "\t\tsubsys = (struct subsys_notif_info *)\n"
                "\t\t\t\tsubsys_notif_add_subsys(subsys_name);\n"
                "\n"
                "\t\tif (!subsys)\n"
                "\t\t\treturn ERR_PTR(-EINVAL);\n"
                "\t}\n",
                "void *subsys_notif_register_notifier(\n"
                "\t\t\tconst char *subsys_name, struct notifier_block *nb)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct subsys_notif_info *subsys;\n"
                "\n"
                "\tif (!subsys_name || !nb)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\n"
                "\tsubsys = _notif_find_subsys(subsys_name);\n"
                "\n"
                "\tif (!subsys) {\n"
                "\n"
                "\t\t/* Possible first time reference to this subsystem. Add it. */\n"
                "\t\tsubsys = (struct subsys_notif_info *)\n"
                "\t\t\t\tsubsys_notif_add_subsys(subsys_name);\n"
                "\n"
                "\t\tif (IS_ERR_OR_NULL(subsys))\n"
                "\t\t\treturn subsys ? subsys : ERR_PTR(-EINVAL);\n"
                "\t}\n",
            ),
            (
                "\tif (!subsys)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = srcu_notifier_chain_unregister(\n",
                "\tif (IS_ERR_OR_NULL(subsys) || !nb)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = srcu_notifier_chain_unregister(\n",
            ),
            (
                "\tif (!early_notif_handle)\n"
                "\t\treturn;\n",
                "\tif (IS_ERR_OR_NULL(early_notif_handle))\n"
                "\t\treturn;\n",
            ),
            (
                "\tif (!subsys)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (notif_type < 0 || notif_type >= SUBSYS_NOTIF_TYPE_COUNT)\n",
                "\tif (IS_ERR_OR_NULL(subsys))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (notif_type < 0 || notif_type >= SUBSYS_NOTIF_TYPE_COUNT)\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/sysmon_subsystem_stats.c",
        "/* COS17_R4_SYSMON_SUBSYS_STATS_FIX */",
        "sysmon_subsystem_stats.c fix SMEM OOB read and zero size_rcvd infinite loop",
        [
            (
                "\tif (IS_ERR_OR_NULL(smem_pointer) || !size) {\n",
                "\tif (IS_ERR_OR_NULL(smem_pointer) || size < sizeof(u32)) { /* COS17_R4_SYSMON_SUBSYS_STATS_FIX */\n",
            ),
            (
                "\t\tcase SYSMON_POWER_STATS_FEATUREID:\n"
                "\n"
                "\t\t\tif (!IS_ERR_OR_NULL(smem_pointer + size_of_u32)) {\n",
                "\t\tcase SYSMON_POWER_STATS_FEATUREID:\n"
                "\n"
                "\t\t\tif (size >= size_of_u32 + sizeof(struct sysmon_smem_power_stats)) {\n",
            ),
            (
                "\t\t\tif (!IS_ERR_OR_NULL(smem_pointer + size_rcvd)\n"
                "\t\t\t\t\t && (size > size_rcvd)) {\n",
                "\t\t\tif (size_rcvd >= size_of_u32 && size > size_rcvd &&\n"
                "\t\t\t    (size - size_rcvd) >= size_of_u32) {\n",
            ),
        ],
    )
