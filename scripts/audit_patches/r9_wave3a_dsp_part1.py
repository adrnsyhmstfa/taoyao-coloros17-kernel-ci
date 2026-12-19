"""Round 9 Wave 3A deep semantic kernel audit: techpack/audio/dsp/ Part 1 (22/22 files audited).

Modified files (19):
  1.  techpack/audio/dsp/adsp-loader.c
  2.  techpack/audio/dsp/apr_elliptic.c
  3.  techpack/audio/dsp/audio_cal_utils.c
  4.  techpack/audio/dsp/audio_calibration.c
  5.  techpack/audio/dsp/audio_notifier.c
  6.  techpack/audio/dsp/audio_pdr.c
  7.  techpack/audio/dsp/audio_ssr.c
  8.  techpack/audio/dsp/digital-cdc-rsc-mgr.c
  9.  techpack/audio/dsp/elliptic/elliptic.c
  10. techpack/audio/dsp/elliptic/elliptic_mixer_controls.c
  11. techpack/audio/dsp/elliptic/elliptic_sysfs.c
  12. techpack/audio/dsp/elliptic/io_modules/msm/elliptic_data_msm_io.c
  13. techpack/audio/dsp/elliptic/io_modules/userspace/elliptic_data_userspace_ctrl.c
  14. techpack/audio/dsp/elliptic/io_modules/userspace/elliptic_data_userspace_io.c
  15. techpack/audio/dsp/model_loader.c
  16. techpack/audio/dsp/msm_audio_ion.c
  17. techpack/audio/dsp/q6adm.c
  18. techpack/audio/dsp/q6common.c
  19. techpack/audio/dsp/q6lsm.c

Audited-clean files (3):
  - techpack/audio/dsp/adsp_err.c (ADSP_ERR_MAX=22 matches adsp_err_code_info[23]; u32 clamped; debugfs disabled under CONFIG_DEBUG_FS=n)
  - techpack/audio/dsp/msm-audio-event-notify.c (thin exported wrappers over kernel atomic/blocking notifier chains)
  - techpack/audio/dsp/q6_init.c (pure module_init/module_exit dispatcher)
"""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply verified Round 9 Wave 3A techpack/audio/dsp/ Part 1 fixes."""
    # =========================================================================
    # 1. techpack/audio/dsp/adsp-loader.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/adsp-loader.c",
        "/* COS17_R9_W3A_ADSP_LOADER_FIX */",
        "adsp-loader.c fix NULL pdev/fail deref, ERR_PTR pil_h, kobject leak, and workqueue init race",
        [
            (
                "\tpriv = platform_get_drvdata(pdev);\n"
                "\tif (!priv)\n"
                "\t\treturn rc;\n"
                "\n"
                "\tadsp_dev = (struct subsys_device *)priv->pil_h;\n"
                "\tif (!adsp_dev)\n"
                "\t\treturn rc;\n",
                "\tif (!pdev) /* COS17_R9_W3A_ADSP_LOADER_FIX */\n"
                "\t\treturn rc;\n"
                "\n"
                "\tpriv = platform_get_drvdata(pdev);\n"
                "\tif (!priv)\n"
                "\t\treturn rc;\n"
                "\n"
                "\tadsp_dev = (struct subsys_device *)priv->pil_h;\n"
                "\tif (IS_ERR_OR_NULL(adsp_dev))\n"
                "\t\treturn rc;\n",
            ),
            (
                "\tstruct platform_device *pdev = adsp_private;\n"
                "\tstruct adsp_loader_private *priv = NULL;\n"
                "\n"
                "\tpriv = platform_get_drvdata(pdev);\n",
                "\tstruct platform_device *pdev = adsp_private;\n"
                "\tstruct adsp_loader_private *priv = NULL;\n"
                "\n"
                "\tif (!pdev)\n"
                "\t\treturn;\n"
                "\n"
                "\tpriv = platform_get_drvdata(pdev);\n",
            ),
            (
                "\tint rc = 0;\n"
                "\tu32 adsp_state;\n"
                "\tconst char *img_name;\n"
                "\tvoid *padsp_restart_cb = &adsp_load_state_notify_cb;\n"
                "\n"
                "\tif (!pdev) { /* COS17_ADSP_LOADER_NULL_FIX */\n"
                "\t\tpr_err(\"%s: Platform device null\\n\", __func__);\n"
                "\t\tgoto fail;\n"
                "\t}\n",
                "\tint rc = 0;\n"
                "\tu32 adsp_state = 0;\n"
                "\tconst char *img_name;\n"
                "\tvoid *padsp_restart_cb = &adsp_load_state_notify_cb;\n"
                "\n"
                "\tif (!pdev) { /* COS17_ADSP_LOADER_NULL_FIX */\n"
                "\t\tpr_err(\"%s: Platform device null\\n\", __func__);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\t\t\tpriv->pil_h = subsystem_get(\"modem\");\n"
                "\t\t\tif (IS_ERR(priv->pil_h)) {\n"
                "\t\t\t\tdev_err(&pdev->dev, \"%s: pil get failed,\\n\",\n"
                "\t\t\t\t\t__func__);\n"
                "\t\t\t\tgoto fail;\n"
                "\t\t\t}\n",
                "\t\t\tpriv->pil_h = subsystem_get(\"modem\");\n"
                "\t\t\tif (IS_ERR(priv->pil_h)) {\n"
                "\t\t\t\tpriv->pil_h = NULL;\n"
                "\t\t\t\tdev_err(&pdev->dev, \"%s: pil get failed,\\n\",\n"
                "\t\t\t\t\t__func__);\n"
                "\t\t\t\tgoto fail;\n"
                "\t\t\t}\n",
            ),
            (
                "\t\t\tif (IS_ERR(priv->pil_h)) {\n"
                "\t\t\t\tdev_err(&pdev->dev, \"%s: pil get failed,\\n\",\n"
                "\t\t\t\t\t__func__);\n"
                "\t\t\t\tgoto fail;\n"
                "\t\t\t}\n"
                "\t\t} else if (adsp_state == APR_SUBSYS_LOADED) {\n",
                "\t\t\tif (IS_ERR(priv->pil_h)) {\n"
                "\t\t\t\tpriv->pil_h = NULL;\n"
                "\t\t\t\tdev_err(&pdev->dev, \"%s: pil get failed,\\n\",\n"
                "\t\t\t\t\t__func__);\n"
                "\t\t\t\tgoto fail;\n"
                "\t\t\t}\n"
                "\t\t} else if (adsp_state == APR_SUBSYS_LOADED) {\n",
            ),
            (
                "\tdev_dbg(&pdev->dev, \"%s: going to call adsp ssr\\n \", __func__);\n"
                "\n"
                "\tpriv = platform_get_drvdata(pdev);\n",
                "\tif (!pdev)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tdev_dbg(&pdev->dev, \"%s: going to call adsp ssr\\n \", __func__);\n"
                "\n"
                "\tpriv = platform_get_drvdata(pdev);\n",
            ),
            (
                "static void adsp_loader_unload(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct adsp_loader_private *priv = NULL;\n"
                "\n"
                "\tpriv = platform_get_drvdata(pdev);\n"
                "\n"
                "\tif (!priv)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (priv->pil_h) {\n",
                "static void adsp_loader_unload(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct adsp_loader_private *priv = NULL;\n"
                "\n"
                "\tif (!pdev)\n"
                "\t\treturn;\n"
                "\n"
                "\tpriv = platform_get_drvdata(pdev);\n"
                "\n"
                "\tif (!priv)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (!IS_ERR_OR_NULL(priv->pil_h)) {\n",
            ),
            (
                "\tif (priv->boot_adsp_obj) {\n"
                "\t\tkobject_del(priv->boot_adsp_obj);\n"
                "\t\tpriv->boot_adsp_obj = NULL;\n"
                "\t}\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int adsp_loader_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct adsp_loader_private *priv = NULL;\n"
                "\n"
                "\tpriv = platform_get_drvdata(pdev);\n"
                "\n"
                "\tif (!priv)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (priv->pil_h) {\n"
                "\t\tsubsystem_put(priv->pil_h);\n"
                "\t\tpriv->pil_h = NULL;\n"
                "\t}\n"
                "\n"
                "\tif (priv->boot_adsp_obj) {\n"
                "\t\tsysfs_remove_group(priv->boot_adsp_obj, priv->attr_group);\n"
                "\t\tkobject_del(priv->boot_adsp_obj);\n"
                "\t\tpriv->boot_adsp_obj = NULL;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
                "\tif (priv->boot_adsp_obj) {\n"
                "\t\tkobject_put(priv->boot_adsp_obj);\n"
                "\t\tpriv->boot_adsp_obj = NULL;\n"
                "\t}\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int adsp_loader_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct adsp_loader_private *priv = NULL;\n"
                "\n"
                "\tpriv = platform_get_drvdata(pdev);\n"
                "\n"
                "\tif (!priv)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (priv->boot_adsp_obj) {\n"
                "\t\tsysfs_remove_group(priv->boot_adsp_obj, priv->attr_group);\n"
                "\t\tkobject_put(priv->boot_adsp_obj);\n"
                "\t\tpriv->boot_adsp_obj = NULL;\n"
                "\t}\n"
                "\n"
                "\tcancel_work_sync(&adsp_ldr_work);\n"
                "\tadsp_private = NULL;\n"
                "\n"
                "\tif (!IS_ERR_OR_NULL(priv->pil_h)) {\n"
                "\t\tsubsystem_put(priv->pil_h);\n"
                "\t\tpriv->pil_h = NULL;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
            ),
            (
                "\tret = adsp_loader_init_sysfs(pdev);\n"
                "\tif (ret != 0) {\n"
                "\t\tdev_err(&pdev->dev, \"%s: Error in initing sysfs\\n\", __func__);\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\tINIT_WORK(&adsp_ldr_work, adsp_load_fw);\n"
                "\tret = adsp_loader_init_sysfs(pdev);\n"
                "\tif (ret != 0) {\n"
                "\t\tdev_err(&pdev->dev, \"%s: Error in initing sysfs\\n\", __func__);\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "\tif (len <= 0 || len > sizeof(u32)) {\n"
                "\t\tdev_dbg(&pdev->dev, \"%s: nvmem cell length out of range: %d\\n\",\n"
                "\t\t\t__func__, len);\n",
                "\tif (!len || len > sizeof(u32)) {\n"
                "\t\tdev_dbg(&pdev->dev, \"%s: nvmem cell length out of range: %zu\\n\",\n"
                "\t\t\t__func__, len);\n",
            ),
            (
                "\tret = of_property_read_string_array(pdev->dev.of_node,\n"
                "\t\t\t\t\t \"adsp-fw-names\",\n"
                "\t\t\t\t\t adsp_fw_name_array,\n"
                "\t\t\t\t\t adsp_fw_cnt);\n"
                "\tif (ret < 0) {\n"
                "\t\tdev_dbg(&pdev->dev, \"%s: unable to read fw-names\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tgoto wqueue;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < adsp_fw_cnt; i++) {\n"
                "\t\tif (adsp_fw_bit_values[i] == adsp_var_idx) {\n"
                "\t\t\tfw_name_size = strlen(adsp_fw_name_array[i]) + 1;\n",
                "\tret = of_property_read_string_array(pdev->dev.of_node,\n"
                "\t\t\t\t\t \"adsp-fw-names\",\n"
                "\t\t\t\t\t adsp_fw_name_array,\n"
                "\t\t\t\t\t adsp_fw_cnt);\n"
                "\tif (ret < adsp_fw_cnt) {\n"
                "\t\tdev_dbg(&pdev->dev, \"%s: unable to read fw-names\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tgoto wqueue;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < adsp_fw_cnt; i++) {\n"
                "\t\tif (adsp_fw_bit_values[i] == adsp_var_idx &&\n"
                "\t\t    adsp_fw_name_array[i]) {\n"
                "\t\t\tfw_name_size = strlen(adsp_fw_name_array[i]) + 1;\n",
            ),
            (
                "wqueue:\n"
                "\tINIT_WORK(&adsp_ldr_work, adsp_load_fw);\n"
                "\tif (adsp_fw_bit_values)\n",
                "wqueue:\n"
                "\tif (adsp_fw_bit_values)\n",
            ),
        ],
    )

    # =========================================================================
    # 2. techpack/audio/dsp/apr_elliptic.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/apr_elliptic.c",
        "/* COS17_R9_W3A_APR_ELLIPTIC_FIX */",
        "apr_elliptic.c guard port index OOB, pkt_size U16_MAX, NULL elus_afe/payload, and uninit dse",
        [
            (
                "\tindex = q6audio_get_port_index(port);\n"
                "\n"
                "\tparam_hdr.module_id = module_id;\n",
                "\tindex = q6audio_get_port_index(port); /* COS17_R9_W3A_APR_ELLIPTIC_FIX */\n"
                "\tif (index < 0 || index >= AFE_MAX_PORTS) {\n"
                "\t\tpr_err(\"%s: Invalid port index = %d\\n\", __func__, index);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (!elus_afe.ptr_afe_apr_lock || !elus_afe.ptr_state ||\n"
                "\t    !elus_afe.ptr_status || !elus_afe.ptr_apr || !elus_afe.ptr_wait)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tparam_hdr.module_id = module_id;\n",
            ),
            (
                "\tif (q6common_is_instance_id_supported()) {\n"
                "\t\tset_param_v3_size += packed_data_size;\n"
                "\t\tset_param_v3 = kzalloc(set_param_v3_size, GFP_KERNEL);\n",
                "\tif (packed_data_size <= 0) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto fail_cmd;\n"
                "\t}\n"
                "\n"
                "\tif (q6common_is_instance_id_supported()) {\n"
                "\t\tif ((u32)packed_data_size > U16_MAX - set_param_v3_size) {\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto fail_cmd;\n"
                "\t\t}\n"
                "\t\tset_param_v3_size += packed_data_size;\n"
                "\t\tset_param_v3 = kzalloc(set_param_v3_size, GFP_KERNEL);\n",
            ),
            (
                "\t\tmutex_lock(elus_afe.ptr_afe_apr_lock);\n"
                "\t\tatomic_set(elus_afe.ptr_state, 1);\n"
                "\t\tatomic_set(elus_afe.ptr_status, 0);\n"
                "\t\tret = apr_send_pkt(*elus_afe.ptr_apr, (uint32_t *) set_param_v3);\n"
                "\t} else {\n"
                "\t\tset_param_v2_size += packed_data_size;\n"
                "\t\tset_param_v2 = kzalloc(set_param_v2_size, GFP_KERNEL);\n",
                "\t\tmutex_lock(elus_afe.ptr_afe_apr_lock);\n"
                "\t\tif (!*elus_afe.ptr_apr) {\n"
                "\t\t\tret = -ENODEV;\n"
                "\t\t\tgoto fail_cmd_lock;\n"
                "\t\t}\n"
                "\t\tatomic_set(elus_afe.ptr_state, 1);\n"
                "\t\tatomic_set(elus_afe.ptr_status, 0);\n"
                "\t\tret = apr_send_pkt(*elus_afe.ptr_apr, (uint32_t *) set_param_v3);\n"
                "\t} else {\n"
                "\t\tif ((u32)packed_data_size > U16_MAX - set_param_v2_size) {\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto fail_cmd;\n"
                "\t\t}\n"
                "\t\tset_param_v2_size += packed_data_size;\n"
                "\t\tset_param_v2 = kzalloc(set_param_v2_size, GFP_KERNEL);\n",
            ),
            (
                "\t\tmutex_lock(elus_afe.ptr_afe_apr_lock);\n"
                "\t\tatomic_set(elus_afe.ptr_state, 1);\n"
                "\t\tatomic_set(elus_afe.ptr_status, 0);\n"
                "\t\tret = apr_send_pkt(*elus_afe.ptr_apr, (uint32_t *) set_param_v2);\n",
                "\t\tmutex_lock(elus_afe.ptr_afe_apr_lock);\n"
                "\t\tif (!*elus_afe.ptr_apr) {\n"
                "\t\t\tret = -ENODEV;\n"
                "\t\t\tgoto fail_cmd_lock;\n"
                "\t\t}\n"
                "\t\tatomic_set(elus_afe.ptr_state, 1);\n"
                "\t\tatomic_set(elus_afe.ptr_status, 0);\n"
                "\t\tret = apr_send_pkt(*elus_afe.ptr_apr, (uint32_t *) set_param_v2);\n",
            ),
            (
                "int32_t elliptic_process_apr_payload(uint32_t *payload)\n"
                "{\n"
                "\tuint32_t payload_size = 0;\n"
                "\tint32_t  ret = -1;\n"
                "\n"
                "\tif (payload[0] == ELLIPTIC_ULTRASOUND_MODULE_TX) {\n",
                "int32_t elliptic_process_apr_payload(uint32_t *payload)\n"
                "{\n"
                "\tuint32_t payload_size = 0;\n"
                "\tint32_t  ret = -1;\n"
                "\n"
                "\tif (!payload)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (payload[0] == ELLIPTIC_ULTRASOUND_MODULE_TX) {\n",
            ),
            (
                "int elliptic_set_hall_state(int state)\n"
                "{\n"
                "\tstruct driver_sensor_event dse;\n"
                "\tint ret = -1;\n",
                "int elliptic_set_hall_state(int state)\n"
                "{\n"
                "\tstruct driver_sensor_event dse = {0};\n"
                "\tint ret = -1;\n",
            ),
        ],
    )

    # =========================================================================
    # 3. techpack/audio/dsp/audio_cal_utils.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/audio_cal_utils.c",
        "/* COS17_R9_W3A_AUDIO_CAL_UTILS_FIX */",
        "audio_cal_utils.c fix NULL derefs, dma_buf leak, realloc cma_mem order, ALL_CAL_BLOCKS locking, and set_cal underflow/overflow",
        [
            (
                "int32_t cal_utils_get_cal_type_version(void *cal_type_data)\n"
                "{\n"
                "\tstruct audio_cal_type_basic *data = NULL;\n"
                "\n"
                "\tdata = (struct audio_cal_type_basic *)cal_type_data;\n"
                "\n"
                "\treturn data->cal_hdr.version;\n"
                "}\n",
                "int32_t cal_utils_get_cal_type_version(void *cal_type_data)\n"
                "{\n"
                "\tstruct audio_cal_type_basic *data = NULL; /* COS17_R9_W3A_AUDIO_CAL_UTILS_FIX */\n"
                "\n"
                "\tdata = (struct audio_cal_type_basic *)cal_type_data;\n"
                "\tif (!data)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn data->cal_hdr.version;\n"
                "}\n",
            ),
            (
                "\tfor (i = 0; i < num_cal_types; i++) {\n"
                "\t\tif ((info[i].reg.cal_type < 0) ||\n"
                "\t\t\t(info[i].reg.cal_type >= MAX_CAL_TYPES)) {\n"
                "\t\t\tpr_err(\"%s: cal type %d at index %d is Invalid!\\n\",\n"
                "\t\t\t\t__func__, info[i].reg.cal_type, i);\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto done;\n"
                "\t\t}\n"
                "\n"
                "\t\tcal_type[i] = create_cal_type_data(&info[i]);\n"
                "\t\tif (cal_type[i] == NULL) {\n"
                "\t\t\tpr_err(\"%s: Could not allocate cal_type of index %d!\\n\",\n"
                "\t\t\t\t__func__, i);\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto done;\n"
                "\t\t}\n"
                "\n"
                "\t\tret = audio_cal_register(1, &info[i].reg);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tpr_err(\"%s: audio_cal_register failed, ret = %d!\\n\",\n"
                "\t\t\t\t__func__, ret);\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto done;\n"
                "\t\t}\n"
                "\t\tpr_debug(\"%s: cal type %d at index %d!\\n\",\n"
                "\t\t\t__func__, info[i].reg.cal_type, i);\n"
                "\t}\n"
                "done:\n"
                "\treturn ret;\n",
                "\tfor (i = 0; i < num_cal_types; i++) {\n"
                "\t\tif ((info[i].reg.cal_type < 0) ||\n"
                "\t\t\t(info[i].reg.cal_type >= MAX_CAL_TYPES)) {\n"
                "\t\t\tpr_err(\"%s: cal type %d at index %d is Invalid!\\n\",\n"
                "\t\t\t\t__func__, info[i].reg.cal_type, i);\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\n"
                "\t\tcal_type[i] = create_cal_type_data(&info[i]);\n"
                "\t\tif (cal_type[i] == NULL) {\n"
                "\t\t\tpr_err(\"%s: Could not allocate cal_type of index %d!\\n\",\n"
                "\t\t\t\t__func__, i);\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\n"
                "\t\tret = audio_cal_register(1, &info[i].reg);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tpr_err(\"%s: audio_cal_register failed, ret = %d!\\n\",\n"
                "\t\t\t\t__func__, ret);\n"
                "\t\t\tmutex_destroy(&cal_type[i]->lock);\n"
                "\t\t\tkfree(cal_type[i]);\n"
                "\t\t\tcal_type[i] = NULL;\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\t\tpr_debug(\"%s: cal type %d at index %d!\\n\",\n"
                "\t\t\t__func__, info[i].reg.cal_type, i);\n"
                "\t}\n"
                "\tgoto done;\n"
                "err:\n"
                "\twhile (--i >= 0) {\n"
                "\t\tif (cal_type[i]) {\n"
                "\t\t\taudio_cal_deregister(1, &cal_type[i]->info.reg);\n"
                "\t\t\tmutex_destroy(&cal_type[i]->lock);\n"
                "\t\t\tkfree(cal_type[i]);\n"
                "\t\t\tcal_type[i] = NULL;\n"
                "\t\t}\n"
                "\t}\n"
                "done:\n"
                "\treturn ret;\n",
            ),
            (
                "\t\tdelete_cal_block(cal_block);\n"
                "\t\tcal_block = NULL;\n"
                "\t}\n"
                "}\n",
                "\t\tmutex_lock(&cal_lock);\n"
                "\t\tdelete_cal_block(cal_block);\n"
                "\t\tmutex_unlock(&cal_lock);\n"
                "\t\tcal_block = NULL;\n"
                "\t}\n"
                "}\n",
            ),
            (
                "\tfor (i = 0; i < num_cal_types; i++) {\n"
                "\t\taudio_cal_deregister(1, &cal_type[i]->info.reg);\n"
                "\t\tdestroy_cal_type_data(cal_type[i]);\n"
                "\t\tcal_type[i] = NULL;\n"
                "\t}\n",
                "\tfor (i = 0; i < num_cal_types; i++) {\n"
                "\t\tif (!cal_type[i])\n"
                "\t\t\tcontinue;\n"
                "\t\taudio_cal_deregister(1, &cal_type[i]->info.reg);\n"
                "\t\tdestroy_cal_type_data(cal_type[i]);\n"
                "\t\tcal_type[i] = NULL;\n"
                "\t}\n",
            ),
            (
                "bool cal_utils_match_buf_num(struct cal_block_data *cal_block,\n"
                "\t\t\t\t\tvoid *user_data)\n"
                "{\n"
                "\tbool ret = false;\n"
                "\tstruct audio_cal_type_basic\t*data = user_data;\n"
                "\n"
                "\tif (cal_block->buffer_number == data->cal_hdr.buffer_number)\n",
                "bool cal_utils_match_buf_num(struct cal_block_data *cal_block,\n"
                "\t\t\t\t\tvoid *user_data)\n"
                "{\n"
                "\tbool ret = false;\n"
                "\tstruct audio_cal_type_basic\t*data = user_data;\n"
                "\n"
                "\tif (!cal_block || !data)\n"
                "\t\treturn false;\n"
                "\n"
                "\tif (cal_block->buffer_number == data->cal_hdr.buffer_number)\n",
            ),
            (
                "err:\n"
                "\tkfree(cal_block->cal_info);\n"
                "\tcal_block->cal_info = NULL;\n"
                "\tkfree(cal_block->client_info);\n"
                "\tcal_block->client_info = NULL;\n"
                "\tkfree(cal_block);\n"
                "\tcal_block = NULL;\n"
                "\treturn cal_block;\n",
                "err:\n"
                "\tkfree(cal_block->cal_info);\n"
                "\tcal_block->cal_info = NULL;\n"
                "\tkfree(cal_block->client_info);\n"
                "\tcal_block->client_info = NULL;\n"
                "\tif (cal_block->map_data.dma_buf != NULL) {\n"
                "\t\tif (cal_block->cma_mem)\n"
                "\t\t\tmsm_audio_ion_free_cma(cal_block->map_data.dma_buf);\n"
                "\t\telse\n"
                "\t\t\tmsm_audio_ion_free(cal_block->map_data.dma_buf);\n"
                "\t\tcal_block->map_data.dma_buf = NULL;\n"
                "\t}\n"
                "\tkfree(cal_block);\n"
                "\tcal_block = NULL;\n"
                "\treturn cal_block;\n",
            ),
            (
                "static int realloc_memory(struct cal_block_data *cal_block)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (cal_block->cma_mem)\n"
                "\t\tmsm_audio_ion_free_cma(cal_block->map_data.dma_buf);\n"
                "\telse\n"
                "\t\tmsm_audio_ion_free(cal_block->map_data.dma_buf);\n"
                "\tcal_block->map_data.dma_buf = NULL;\n"
                "\tcal_block->cal_data.size = 0;\n"
                "\n"
                "\tret = cal_block_ion_alloc(cal_block);\n",
                "static int realloc_memory(struct cal_block_data *cal_block,\n"
                "\t\t\t  bool new_cma_mem, int32_t new_handle)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (cal_block->map_data.dma_buf != NULL) {\n"
                "\t\tif (cal_block->cma_mem)\n"
                "\t\t\tmsm_audio_ion_free_cma(cal_block->map_data.dma_buf);\n"
                "\t\telse\n"
                "\t\t\tmsm_audio_ion_free(cal_block->map_data.dma_buf);\n"
                "\t\tcal_block->map_data.dma_buf = NULL;\n"
                "\t}\n"
                "\tcal_block->cal_data.size = 0;\n"
                "\tcal_block->cma_mem = new_cma_mem;\n"
                "\tcal_block->map_data.ion_map_handle = new_handle;\n"
                "\n"
                "\tret = cal_block_ion_alloc(cal_block);\n",
            ),
            (
                "\tif (cal_type == NULL) {\n"
                "\t\tpr_err(\"%s: cal_type is NULL!\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto done;\n"
                "\t}\n"
                "\tif (data_size < sizeof(struct audio_cal_type_alloc)) {\n",
                "\tif (cal_type == NULL || alloc_data == NULL) {\n"
                "\t\tpr_err(\"%s: cal_type or data is NULL!\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto done;\n"
                "\t}\n"
                "\tif (data_size < sizeof(struct audio_cal_type_alloc)) {\n",
            ),
            (
                "\tif (cal_block != NULL) {\n"
                "\t\tcal_block->cma_mem = alloc_data->cal_data.cma_mem;\n"
                "\t\tret = unmap_memory(cal_type, cal_block);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tgoto err;\n"
                "\t\tret = realloc_memory(cal_block);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tgoto err;\n",
                "\tif (cal_block != NULL) {\n"
                "\t\tret = unmap_memory(cal_type, cal_block);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tgoto err;\n"
                "\t\tret = realloc_memory(cal_block, alloc_data->cal_data.cma_mem,\n"
                "\t\t\t\t     alloc_data->cal_data.mem_handle);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tgoto err;\n",
            ),
            (
                "\tif (cal_type == NULL) {\n"
                "\t\tpr_err(\"%s: cal_type is NULL!\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto done;\n"
                "\t}\n"
                "\n"
                "\tif (data_size < sizeof(struct audio_cal_type_dealloc)) {\n",
                "\tif (cal_type == NULL || dealloc_data == NULL) {\n"
                "\t\tpr_err(\"%s: cal_type or data is NULL!\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto done;\n"
                "\t}\n"
                "\n"
                "\tif (data_size < sizeof(struct audio_cal_type_dealloc)) {\n",
            ),
            (
                "\tif ((dealloc_data->cal_data.mem_handle == -1) &&\n"
                "\t\t(dealloc_data->cal_hdr.buffer_number == ALL_CAL_BLOCKS)) {\n"
                "\t\tdestroy_all_cal_blocks(cal_type);\n"
                "\t\tgoto done;\n"
                "\t}\n",
                "\tif ((dealloc_data->cal_data.mem_handle == -1) &&\n"
                "\t\t(dealloc_data->cal_hdr.buffer_number == ALL_CAL_BLOCKS)) {\n"
                "\t\tmutex_lock(&cal_type->lock);\n"
                "\t\tdestroy_all_cal_blocks(cal_type);\n"
                "\t\tmutex_unlock(&cal_type->lock);\n"
                "\t\tgoto done;\n"
                "\t}\n",
            ),
            (
                "\tif (cal_type == NULL) {\n"
                "\t\tpr_err(\"%s: cal_type is NULL!\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto done;\n"
                "\t}\n"
                "\n"
                "\tif ((client_info_size > 0) && (client_info == NULL)) {\n"
                "\t\tpr_err(\"%s: User info pointer is NULL but size is %zd!\\n\",\n"
                "\t\t\t__func__, client_info_size);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto done;\n"
                "\t}\n"
                "\n"
                "\tif ((data_size > get_user_cal_type_size(\n"
                "\t\tcal_type->info.reg.cal_type)) || (data_size < 0)) {\n",
                "\tif (cal_type == NULL || basic_data == NULL) {\n"
                "\t\tpr_err(\"%s: cal_type or data is NULL!\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto done;\n"
                "\t}\n"
                "\n"
                "\tif ((client_info_size > 0) && (client_info == NULL)) {\n"
                "\t\tpr_err(\"%s: User info pointer is NULL but size is %zd!\\n\",\n"
                "\t\t\t__func__, client_info_size);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto done;\n"
                "\t}\n"
                "\n"
                "\tif ((data_size < sizeof(struct audio_cal_type_basic)) ||\n"
                "\t    (data_size > get_user_cal_type_size(\n"
                "\t\tcal_type->info.reg.cal_type)) ||\n"
                "\t    ((data_size - sizeof(struct audio_cal_type_basic)) >\n"
                "\t\tget_cal_info_size(cal_type->info.reg.cal_type))) {\n",
            ),
            (
                "\tif (client_info_size > 0) {\n"
                "\t\tmemcpy(cal_block->client_info,\n"
                "\t\t\tclient_info,\n"
                "\t\t\tclient_info_size);\n"
                "\t}\n"
                "\n"
                "\tmemcpy(cal_block->cal_info,\n"
                "\t\t((uint8_t *)data + sizeof(struct audio_cal_type_basic)),\n"
                "\t\tdata_size - sizeof(struct audio_cal_type_basic));\n",
                "\tif (client_info_size > 0) {\n"
                "\t\tif (!cal_block->client_info ||\n"
                "\t\t    client_info_size > cal_block->client_info_size) {\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\t\tmemcpy(cal_block->client_info,\n"
                "\t\t\tclient_info,\n"
                "\t\t\tclient_info_size);\n"
                "\t}\n"
                "\n"
                "\tif (data_size > sizeof(struct audio_cal_type_basic))\n"
                "\t\tmemcpy(cal_block->cal_info,\n"
                "\t\t\t((uint8_t *)data + sizeof(struct audio_cal_type_basic)),\n"
                "\t\t\tdata_size - sizeof(struct audio_cal_type_basic));\n",
            ),
        ],
    )

    # =========================================================================
    # 4. techpack/audio/dsp/audio_calibration.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/audio_calibration.c",
        "/* COS17_R9_W3A_AUDIO_CALIBRATION_FIX */",
        "audio_calibration.c fix register rollback count, dealloc_all_clients lock/init, ioctl bounds, and exit order",
        [
            (
                "err:\n"
                "\taudio_cal_deregister(num_cal_types, reg_data);\n"
                "done:\n"
                "\treturn ret;\n"
                "}\n",
                "err: /* COS17_R9_W3A_AUDIO_CALIBRATION_FIX */\n"
                "\tif (i > 0)\n"
                "\t\taudio_cal_deregister(i, reg_data);\n"
                "done:\n"
                "\treturn ret;\n"
                "}\n",
            ),
            (
                "static void dealloc_all_clients(void)\n"
                "{\n"
                "\tint i = 0;\n"
                "\tstruct audio_cal_type_dealloc dealloc_data;\n"
                "\n"
                "\tpr_debug(\"%s\\n\", __func__);\n"
                "\n"
                "\tdealloc_data.cal_hdr.version = VERSION_0_0;\n"
                "\tdealloc_data.cal_hdr.buffer_number = ALL_CAL_BLOCKS;\n"
                "\tdealloc_data.cal_data.mem_handle = -1;\n"
                "\n"
                "\tfor (; i < MAX_CAL_TYPES; i++)\n"
                "\t\tcall_deallocs(i, sizeof(dealloc_data), &dealloc_data);\n"
                "}\n",
                "static void dealloc_all_clients(void)\n"
                "{\n"
                "\tint i = 0;\n"
                "\tstruct audio_cal_type_dealloc dealloc_data;\n"
                "\n"
                "\tpr_debug(\"%s\\n\", __func__);\n"
                "\n"
                "\tmemset(&dealloc_data, 0, sizeof(dealloc_data));\n"
                "\tdealloc_data.cal_hdr.version = VERSION_0_0;\n"
                "\tdealloc_data.cal_hdr.buffer_number = ALL_CAL_BLOCKS;\n"
                "\tdealloc_data.cal_data.mem_handle = -1;\n"
                "\n"
                "\tfor (; i < MAX_CAL_TYPES; i++) {\n"
                "\t\tmutex_lock(&audio_cal.cal_mutex[i]);\n"
                "\t\tcall_deallocs(i, sizeof(dealloc_data), &dealloc_data);\n"
                "\t\tmutex_unlock(&audio_cal.cal_mutex[i]);\n"
                "\t}\n"
                "}\n",
            ),
            (
                "\t} else if ((data->hdr.cal_type_size <\n"
                "\t\tsizeof(struct audio_cal_type_basic)) ||\n",
                "\t} else if ((data->hdr.cal_type_size < 0) ||\n"
                "\t\t(data->hdr.cal_type_size <\n"
                "\t\tsizeof(struct audio_cal_type_basic)) ||\n",
            ),
            (
                "\tif (cmd == AUDIO_GET_CALIBRATION) {\n"
                "\t\tif (data->hdr.cal_type_size == 0)\n"
                "\t\t\tgoto unlock;\n"
                "\t\tif (data == NULL)\n"
                "\t\t\tgoto unlock;\n"
                "\t\tif (copy_to_user(arg, data,\n"
                "\t\t\tsizeof(data->hdr) + data->hdr.cal_type_size)) {\n",
                "\tif (cmd == AUDIO_GET_CALIBRATION) {\n"
                "\t\tif (data->hdr.cal_type_size <= 0)\n"
                "\t\t\tgoto unlock;\n"
                "\t\tif (copy_to_user(arg, data,\n"
                "\t\t\tsizeof(data->hdr) + data->hdr.cal_type_size)) {\n",
            ),
            (
                "void audio_cal_exit(void)\n"
                "{\n"
                "\tint i = 0;\n"
                "\tstruct list_head *ptr, *next;\n"
                "\tstruct audio_cal_client_info *client_info_node;\n"
                "\n"
                "\tfor (; i < MAX_CAL_TYPES; i++) {\n"
                "\t\tlist_for_each_safe(ptr, next,\n"
                "\t\t\t&audio_cal.client_info[i]) {\n"
                "\t\t\tclient_info_node = list_entry(ptr,\n"
                "\t\t\t\tstruct audio_cal_client_info, list);\n"
                "\t\t\tlist_del(&client_info_node->list);\n"
                "\t\t\tkfree(client_info_node->callbacks);\n"
                "\t\t\tclient_info_node->callbacks = NULL;\n"
                "\t\t\tkfree(client_info_node);\n"
                "\t\t\tclient_info_node = NULL;\n"
                "\t\t}\n"
                "\t\tmutex_destroy(&audio_cal.cal_mutex[i]);\n"
                "\t}\n"
                "\tmutex_destroy(&audio_cal.common_lock);\n"
                "\tmisc_deregister(&audio_cal_misc);\n"
                "}\n",
                "void audio_cal_exit(void)\n"
                "{\n"
                "\tint i = 0;\n"
                "\tstruct list_head *ptr, *next;\n"
                "\tstruct audio_cal_client_info *client_info_node;\n"
                "\n"
                "\tmisc_deregister(&audio_cal_misc);\n"
                "\tfor (; i < MAX_CAL_TYPES; i++) {\n"
                "\t\tlist_for_each_safe(ptr, next,\n"
                "\t\t\t&audio_cal.client_info[i]) {\n"
                "\t\t\tclient_info_node = list_entry(ptr,\n"
                "\t\t\t\tstruct audio_cal_client_info, list);\n"
                "\t\t\tlist_del(&client_info_node->list);\n"
                "\t\t\tkfree(client_info_node->callbacks);\n"
                "\t\t\tclient_info_node->callbacks = NULL;\n"
                "\t\t\tkfree(client_info_node);\n"
                "\t\t\tclient_info_node = NULL;\n"
                "\t\t}\n"
                "\t\tmutex_destroy(&audio_cal.cal_mutex[i]);\n"
                "\t}\n"
                "\tmutex_destroy(&audio_cal.common_lock);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 5. techpack/audio/dsp/audio_notifier.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/audio_notifier.c",
        "/* COS17_R9_W3A_AUDIO_NOTIFIER_FIX */",
        "audio_notifier.c guard NULL notifier_call and invalid service handle on deregister",
        [
            (
                "static int audio_notifier_dereg_service(int service, int domain)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tswitch (service) {\n",
                "static int audio_notifier_dereg_service(int service, int domain)\n"
                "{\n"
                "\tint ret; /* COS17_R9_W3A_AUDIO_NOTIFIER_FIX */\n"
                "\n"
                "\tif (service < 0 || service >= AUDIO_NOTIFIER_MAX_SERVICES ||\n"
                "\t    domain < 0 || domain >= AUDIO_NOTIFIER_MAX_DOMAINS)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (IS_ERR_OR_NULL(service_data[service][domain].handle)) {\n"
                "\t\tservice_data[service][domain].state = AUDIO_NOTIFIER_SERVICE_DOWN;\n"
                "\t\tservice_data[service][domain].handle = NULL;\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tswitch (service) {\n",
            ),
            (
                "\t} else if (nb == NULL) {\n"
                "\t\tpr_err(\"%s: Notifier block is NULL\\n\", __func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto done;\n"
                "\t}\n",
                "\t} else if (nb == NULL || nb->notifier_call == NULL) {\n"
                "\t\tpr_err(\"%s: Notifier block or callback is NULL\\n\", __func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto done;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 6. techpack/audio/dsp/audio_pdr.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/audio_pdr.c",
        "/* COS17_R9_W3A_AUDIO_PDR_FIX */",
        "audio_pdr.c guard NULL locator data, NULL domain_list, and ERR_PTR/NULL handles",
        [
            (
                "\tmemcpy(&audio_pdr_services, data,\n"
                "\t\tsizeof(audio_pdr_services[AUDIO_PDR_DOMAIN_ADSP]));\n",
                "\tif (!data) /* COS17_R9_W3A_AUDIO_PDR_FIX */\n"
                "\t\tgoto done;\n"
                "\n"
                "\tmemcpy(&audio_pdr_services[AUDIO_PDR_DOMAIN_ADSP], data,\n"
                "\t\tsizeof(audio_pdr_services[AUDIO_PDR_DOMAIN_ADSP]));\n",
            ),
            (
                "\tif ((domain_id < 0) ||\n"
                "\t    (domain_id >= AUDIO_PDR_DOMAIN_MAX)) {\n"
                "\t\tpr_err(\"%s: Invalid service ID %d\\n\", __func__, domain_id);\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\t}\n"
                "\n"
                "\thandle = service_notif_register_notifier(\n",
                "\tif ((domain_id < 0) ||\n"
                "\t    (domain_id >= AUDIO_PDR_DOMAIN_MAX) ||\n"
                "\t    !nb || !curr_state) {\n"
                "\t\tpr_err(\"%s: Invalid service ID %d or params\\n\", __func__, domain_id);\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\t}\n"
                "\tif (!audio_pdr_services[domain_id].domain_list ||\n"
                "\t    audio_pdr_services[domain_id].total_domains <= 0) {\n"
                "\t\tpr_err(\"%s: PDR domain_list unavailable for %d\\n\", __func__, domain_id);\n"
                "\t\treturn ERR_PTR(-ENODEV);\n"
                "\t}\n"
                "\n"
                "\thandle = service_notif_register_notifier(\n",
            ),
            (
                "\tif (service_handle == NULL) {\n"
                "\t\tpr_err(\"%s: service handle is NULL\\n\", __func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto done;\n"
                "\t}\n",
                "\tif (IS_ERR_OR_NULL(service_handle) || !nb) {\n"
                "\t\tpr_err(\"%s: service handle or nb is invalid\\n\", __func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto done;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 7. techpack/audio/dsp/audio_ssr.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/audio_ssr.c",
        "/* COS17_R9_W3A_AUDIO_SSR_FIX */",
        "audio_ssr.c guard NULL notifier_block and ERR_PTR/NULL handle",
        [
            (
                "void *audio_ssr_register(int domain_id, struct notifier_block *nb)\n"
                "{\n"
                "\tif ((domain_id < 0) ||\n"
                "\t    (domain_id >= AUDIO_SSR_DOMAIN_MAX)) {\n"
                "\t\tpr_err(\"%s: Invalid service ID %d\\n\", __func__, domain_id);\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\t}\n",
                "void *audio_ssr_register(int domain_id, struct notifier_block *nb)\n"
                "{\n"
                "\tif ((domain_id < 0) || /* COS17_R9_W3A_AUDIO_SSR_FIX */\n"
                "\t    (domain_id >= AUDIO_SSR_DOMAIN_MAX) ||\n"
                "\t    (domain_id >= ARRAY_SIZE(audio_ssr_domains)) ||\n"
                "\t    !nb) {\n"
                "\t\tpr_err(\"%s: Invalid service ID %d or nb\\n\", __func__, domain_id);\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\t}\n",
            ),
            (
                "int audio_ssr_deregister(void *handle, struct notifier_block *nb)\n"
                "{\n"
                "\treturn subsys_notif_unregister_notifier(handle, nb);\n"
                "}\n",
                "int audio_ssr_deregister(void *handle, struct notifier_block *nb)\n"
                "{\n"
                "\tif (IS_ERR_OR_NULL(handle) || !nb)\n"
                "\t\treturn -EINVAL;\n"
                "\treturn subsys_notif_unregister_notifier(handle, nb);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 8. techpack/audio/dsp/digital-cdc-rsc-mgr.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/digital-cdc-rsc-mgr.c",
        "/* COS17_R9_W3A_DIGITAL_CDC_RSC_MGR_FIX */",
        "digital-cdc-rsc-mgr.c guard ERR_PTR clk handle and clear is_init_done before mutex_destroy",
        [
            (
                "#include <linux/clk.h>\n"
                "#include <linux/clk-provider.h>\n",
                "#include <linux/clk.h> /* COS17_R9_W3A_DIGITAL_CDC_RSC_MGR_FIX */\n"
                "#include <linux/clk-provider.h>\n"
                "#include <linux/err.h>\n",
            ),
            (
                "int digital_cdc_rsc_mgr_hw_vote_enable(struct clk* vote_handle)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (!is_init_done || vote_handle == NULL) {\n",
                "int digital_cdc_rsc_mgr_hw_vote_enable(struct clk* vote_handle)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (!is_init_done || IS_ERR_OR_NULL(vote_handle)) {\n",
            ),
            (
                "void digital_cdc_rsc_mgr_hw_vote_disable(struct clk* vote_handle)\n"
                "{\n"
                "\tif (!is_init_done || vote_handle == NULL) {\n",
                "void digital_cdc_rsc_mgr_hw_vote_disable(struct clk* vote_handle)\n"
                "{\n"
                "\tif (!is_init_done || IS_ERR_OR_NULL(vote_handle)) {\n",
            ),
            (
                "void digital_cdc_rsc_mgr_hw_vote_reset(struct clk* vote_handle)\n"
                "{\n"
                "\tint count = 0;\n"
                "\n"
                "\tif (!is_init_done || vote_handle == NULL) {\n",
                "void digital_cdc_rsc_mgr_hw_vote_reset(struct clk* vote_handle)\n"
                "{\n"
                "\tint count = 0;\n"
                "\n"
                "\tif (!is_init_done || IS_ERR_OR_NULL(vote_handle)) {\n",
            ),
            (
                "void digital_cdc_rsc_mgr_exit(void)\n"
                "{\n"
                "\tmutex_destroy(&hw_vote_lock);\n"
                "\tis_init_done = false;\n"
                "}\n",
                "void digital_cdc_rsc_mgr_exit(void)\n"
                "{\n"
                "\tis_init_done = false;\n"
                "\tmutex_destroy(&hw_vote_lock);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 9. techpack/audio/dsp/elliptic/elliptic.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/elliptic/elliptic.c",
        "/* COS17_R9_W3A_ELLIPTIC_CORE_FIX */",
        "elliptic.c fix isr_swap_buffer race, device_poll NULL, init error unwinding/err code, and exit UAF order",
        [
            (
                "\tif (major != elliptic_major || minor < 0\n"
                "\t\t|| minor >= ELLIPTIC_NUM_DEVICES) {\n",
                "\tif (!elliptic_devices || major != elliptic_major || /* COS17_R9_W3A_ELLIPTIC_CORE_FIX */\n"
                "\t\tminor >= ELLIPTIC_NUM_DEVICES) {\n",
            ),
            (
                "\tif (result == 0) {\n"
                "\t\tspin_lock_irqsave(&elliptic_data->fifo_isr_spinlock, flags);\n"
                "\n"
                "\t\tfifo_result = kfifo_out(&elliptic_data->fifo_isr,\n"
                "\t\t\telliptic_data->isr_swap_buffer, ELLIPTIC_MSG_BUF_SIZE);\n"
                "\n"
                "\t\tspin_unlock_irqrestore(&elliptic_data->fifo_isr_spinlock,\n"
                "\t\t\tflags);\n"
                "\n"
                "\t\tif (fifo_result == 0) {\n"
                "\t\t\tEL_PRINT_E(\"failed to copy: fifo isr -> swap buffer %u\",\n"
                "\t\t\t\tfifo_result);\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\n"
                "\t\tmutex_lock(&elliptic_data->user_buffer_lock);\n"
                "\n"
                "\t\tnum_copied = copy_to_user(user_buffer,\n"
                "\t\t\t\t\t\telliptic_data->isr_swap_buffer,\n"
                "\t\t\t\t\t\tELLIPTIC_MSG_BUF_SIZE);\n"
                "\n"
                "\t\tmutex_unlock(&elliptic_data->user_buffer_lock);\n",
                "\tif (result == 0) {\n"
                "\t\tmutex_lock(&elliptic_data->user_buffer_lock);\n"
                "\t\tspin_lock_irqsave(&elliptic_data->fifo_isr_spinlock, flags);\n"
                "\n"
                "\t\tfifo_result = kfifo_out(&elliptic_data->fifo_isr,\n"
                "\t\t\telliptic_data->isr_swap_buffer, ELLIPTIC_MSG_BUF_SIZE);\n"
                "\n"
                "\t\tspin_unlock_irqrestore(&elliptic_data->fifo_isr_spinlock,\n"
                "\t\t\tflags);\n"
                "\n"
                "\t\tif (fifo_result == 0) {\n"
                "\t\t\tmutex_unlock(&elliptic_data->user_buffer_lock);\n"
                "\t\t\tEL_PRINT_E(\"failed to copy: fifo isr -> swap buffer %u\",\n"
                "\t\t\t\tfifo_result);\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\t\tif (fifo_result < ELLIPTIC_MSG_BUF_SIZE)\n"
                "\t\t\tmemset(elliptic_data->isr_swap_buffer + fifo_result, 0,\n"
                "\t\t\t       ELLIPTIC_MSG_BUF_SIZE - fifo_result);\n"
                "\n"
                "\t\tnum_copied = copy_to_user(user_buffer,\n"
                "\t\t\t\t\t\telliptic_data->isr_swap_buffer,\n"
                "\t\t\t\t\t\tELLIPTIC_MSG_BUF_SIZE);\n"
                "\n"
                "\t\tmutex_unlock(&elliptic_data->user_buffer_lock);\n",
            ),
            (
                "\tmask = 0;\n"
                "\tdevice = (struct elliptic_device *)file->private_data;\n"
                "\telliptic_data = (struct elliptic_data *)&device->el_data;\n",
                "\tmask = 0;\n"
                "\tdevice = (struct elliptic_device *)file->private_data;\n"
                "\tif (!device)\n"
                "\t\treturn POLLERR;\n"
                "\telliptic_data = (struct elliptic_data *)&device->el_data;\n",
            ),
            (
                "\t\tkfree(elliptic_devices);\n"
                "\t}\n"
                "\n"
                "\tif (elliptic_class)\n"
                "\t\tclass_destroy(elliptic_class);\n",
                "\t\tkfree(elliptic_devices);\n"
                "\t\telliptic_devices = NULL;\n"
                "\t}\n"
                "\n"
                "\tif (elliptic_class) {\n"
                "\t\tclass_destroy(elliptic_class);\n"
                "\t\telliptic_class = NULL;\n"
                "\t}\n",
            ),
            (
                "\tfor (i = 0; i < ELLIPTIC_NUM_DEVICES; ++i) {\n"
                "\t\tif (elliptic_device_initialize(&elliptic_devices[i], i,\n"
                "\t\t\telliptic_class)) {\n"
                "\t\t\tdevices_to_destroy = i;\n"
                "\t\t\tEL_PRINT_E(\"elliptic device initialize failed %d\", i);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (elliptic_data_initialize(&elliptic_devices[i].el_data,\n"
                "\t\t\tELLIPTIC_DATA_FIFO_SIZE, ELLIPTIC_WAKEUP_TIMEOUT, i)) {\n"
                "\t\t\tEL_PRINT_E(\"elliptic data initialize failed failed %d\", i);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (elliptic_initialize_sysfs())\n"
                "\t\tgoto fail;\n"
                "\n"
                "\tif (elliptic_data_io_initialize())\n"
                "\t\tgoto fail;\n"
                "\n"
                "\tif (elliptic_userspace_io_driver_init())\n"
                "\t\tgoto fail;\n"
                "\n"
                "\n"
                "\tif (elliptic_userspace_ctrl_driver_init())\n"
                "\t\tgoto fail;\n"
                "\n"
                "\twake_source = wakeup_source_register(NULL, \"elliptic_wake_source\");\n"
                "\tif (wake_source == NULL) {\n"
                "\t\tEL_PRINT_E(\"wake_source register failed\");\n"
                "\t\tgoto fail;\n"
                "\t}\n",
                "\tfor (i = 0; i < ELLIPTIC_NUM_DEVICES; ++i) {\n"
                "\t\terr = elliptic_device_initialize(&elliptic_devices[i], i,\n"
                "\t\t\telliptic_class);\n"
                "\t\tif (err) {\n"
                "\t\t\tdevices_to_destroy = i;\n"
                "\t\t\tEL_PRINT_E(\"elliptic device initialize failed %d\", i);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\n"
                "\t\terr = elliptic_data_initialize(&elliptic_devices[i].el_data,\n"
                "\t\t\tELLIPTIC_DATA_FIFO_SIZE, ELLIPTIC_WAKEUP_TIMEOUT, i);\n"
                "\t\tif (err) {\n"
                "\t\t\tdevices_to_destroy = i + 1;\n"
                "\t\t\tEL_PRINT_E(\"elliptic data initialize failed failed %d\", i);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t}\n"
                "\tdevices_to_destroy = ELLIPTIC_NUM_DEVICES;\n"
                "\n"
                "\terr = elliptic_initialize_sysfs();\n"
                "\tif (err)\n"
                "\t\tgoto fail;\n"
                "\n"
                "\terr = elliptic_data_io_initialize();\n"
                "\tif (err)\n"
                "\t\tgoto fail_sysfs;\n"
                "\n"
                "\terr = elliptic_userspace_io_driver_init();\n"
                "\tif (err)\n"
                "\t\tgoto fail_sysfs;\n"
                "\n"
                "\terr = elliptic_userspace_ctrl_driver_init();\n"
                "\tif (err)\n"
                "\t\tgoto fail_us_io;\n"
                "\n"
                "\twake_source = wakeup_source_register(NULL, \"elliptic_wake_source\");\n"
                "\tif (wake_source == NULL) {\n"
                "\t\terr = -ENOMEM;\n"
                "\t\tEL_PRINT_E(\"wake_source register failed\");\n"
                "\t\tgoto fail_us_ctrl;\n"
                "\t}\n",
            ),
            (
                "fail:\n"
                "\telliptic_driver_cleanup(devices_to_destroy);\n"
                "\treturn err;\n"
                "}\n"
                "\n"
                "\n"
                "void elliptic_driver_exit(void)\n"
                "{\n"
                "\twakeup_source_unregister(wake_source);\n"
                "\n"
                "\telliptic_cleanup_sysfs();\n"
                "\telliptic_driver_cleanup(ELLIPTIC_NUM_DEVICES);\n"
                "\telliptic_userspace_io_driver_exit();\n"
                "\telliptic_userspace_ctrl_driver_exit();\n"
                "}\n",
                "fail_us_ctrl:\n"
                "\telliptic_userspace_ctrl_driver_exit();\n"
                "fail_us_io:\n"
                "\telliptic_userspace_io_driver_exit();\n"
                "fail_sysfs:\n"
                "\telliptic_cleanup_sysfs();\n"
                "fail:\n"
                "\telliptic_driver_cleanup(devices_to_destroy);\n"
                "\treturn err;\n"
                "}\n"
                "\n"
                "\n"
                "void elliptic_driver_exit(void)\n"
                "{\n"
                "\telliptic_userspace_ctrl_driver_exit();\n"
                "\telliptic_userspace_io_driver_exit();\n"
                "\telliptic_cleanup_sysfs();\n"
                "\telliptic_driver_cleanup(ELLIPTIC_NUM_DEVICES);\n"
                "\tif (wake_source) {\n"
                "\t\twakeup_source_unregister(wake_source);\n"
                "\t\twake_source = NULL;\n"
                "\t}\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 10. techpack/audio/dsp/elliptic/elliptic_mixer_controls.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/elliptic/elliptic_mixer_controls.c",
        "/* COS17_R9_W3A_ELLIPTIC_MIXER_FIX */",
        "elliptic_mixer_controls.c guard NULL pointers, zero-init stack param structs, and fix calibration_method switch fallthrough",
        [
            (
                "void elliptic_set_calibration_data(uint8_t *calib_data, size_t size)\n"
                "{\n"
                "\tstruct elliptic_shared_data_block *calibration_obj = NULL;\n"
                "\n"
                "\tif (size == ELLIPTIC_CALIBRATION_DATA_SIZE) {\n",
                "void elliptic_set_calibration_data(uint8_t *calib_data, size_t size)\n"
                "{\n"
                "\tstruct elliptic_shared_data_block *calibration_obj = NULL; /* COS17_R9_W3A_ELLIPTIC_MIXER_FIX */\n"
                "\n"
                "\tif (!calib_data)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (size == ELLIPTIC_CALIBRATION_DATA_SIZE) {\n",
            ),
            (
                "\tif (calibration_obj == NULL) {\n"
                "\t\tEL_PRINT_E(\n"
                "\t\t\t\"ell..set_calibration_data() calib=NULL (%zu)\", size);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tmemcpy((u8 *)calibration_obj->buffer, calib_data, size);\n"
                "}\n"
                "\n"
                "void elliptic_set_diagnostics_data(uint8_t *diag_data, size_t size)\n"
                "{\n"
                "\tstruct elliptic_shared_data_block *diagnostics_obj = NULL;\n"
                "\n"
                "\tif (size <= ELLIPTIC_DIAGNOSTICS_DATA_SIZE) {\n"
                "\t\tdiagnostics_obj =\n"
                "\t\t\telliptic_get_shared_obj(\n"
                "\t\t\t\tELLIPTIC_OBJ_ID_DIAGNOSTICS_DATA);\n"
                "\t\tif (diagnostics_obj == NULL) {\n"
                "\t\t\tEL_PRINT_E(\"el..set_diagnostics_data() NULL (%zu)\",\n"
                "\t\t\t\tsize);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tmemcpy((uint8_t *)&elliptic_engine_diagnostics_data_cache,\n"
                "\t\t\tdiag_data, size);\n"
                "\t\tmemcpy((u8 *)diagnostics_obj->buffer, diag_data, size);\n"
                "\t}\n"
                "}\n",
                "\tif (calibration_obj == NULL || !calibration_obj->buffer ||\n"
                "\t    size > calibration_obj->size) {\n"
                "\t\tEL_PRINT_E(\n"
                "\t\t\t\"ell..set_calibration_data() calib=NULL (%zu)\", size);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tmemcpy((u8 *)calibration_obj->buffer, calib_data, size);\n"
                "}\n"
                "\n"
                "void elliptic_set_diagnostics_data(uint8_t *diag_data, size_t size)\n"
                "{\n"
                "\tstruct elliptic_shared_data_block *diagnostics_obj = NULL;\n"
                "\n"
                "\tif (!diag_data)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (size <= ELLIPTIC_DIAGNOSTICS_DATA_SIZE) {\n"
                "\t\tdiagnostics_obj =\n"
                "\t\t\telliptic_get_shared_obj(\n"
                "\t\t\t\tELLIPTIC_OBJ_ID_DIAGNOSTICS_DATA);\n"
                "\t\tif (diagnostics_obj == NULL || !diagnostics_obj->buffer ||\n"
                "\t\t    size > diagnostics_obj->size) {\n"
                "\t\t\tEL_PRINT_E(\"el..set_diagnostics_data() NULL (%zu)\",\n"
                "\t\t\t\tsize);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tmemcpy((uint8_t *)&elliptic_engine_diagnostics_data_cache,\n"
                "\t\t\tdiag_data, size);\n"
                "\t\tmemcpy((u8 *)diagnostics_obj->buffer, diag_data, size);\n"
                "\t}\n"
                "}\n",
            ),
            (
                "int get_elliptic_calibration_data(uint8_t *caldata, uint32_t max_size)\n"
                "{\n"
                "\tuint32_t copied;\n"
                "\n"
                "\tcopied = ELLIPTIC_CALIBRATION_DATA_SIZE;\n",
                "int get_elliptic_calibration_data(uint8_t *caldata, uint32_t max_size)\n"
                "{\n"
                "\tuint32_t copied;\n"
                "\n"
                "\tif (!caldata)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tcopied = ELLIPTIC_CALIBRATION_DATA_SIZE;\n",
            ),
            (
                "int get_elliptic_calibration_v2_data(uint8_t *caldata, uint32_t max_size)\n"
                "{\n"
                "\tuint32_t copied;\n"
                "\n"
                "\tcopied = ELLIPTIC_CALIBRATION_V2_DATA_SIZE;\n",
                "int get_elliptic_calibration_v2_data(uint8_t *caldata, uint32_t max_size)\n"
                "{\n"
                "\tuint32_t copied;\n"
                "\n"
                "\tif (!caldata)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tcopied = ELLIPTIC_CALIBRATION_V2_DATA_SIZE;\n",
            ),
            (
                "int get_elliptic_diagnostics_data(uint8_t *diagdata, uint32_t max_size)\n"
                "{\n"
                "\tuint32_t copied;\n"
                "\n"
                "\tcopied = ELLIPTIC_DIAGNOSTICS_DATA_SIZE;\n",
                "int get_elliptic_diagnostics_data(uint8_t *diagdata, uint32_t max_size)\n"
                "{\n"
                "\tuint32_t copied;\n"
                "\n"
                "\tif (!diagdata)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tcopied = ELLIPTIC_DIAGNOSTICS_DATA_SIZE;\n",
            ),
            (
                "int elliptic_calibration_param_put(\n"
                "\tstruct snd_kcontrol *kcontrol,\n"
                "\tstruct snd_ctl_elem_value *ucontrol)\n"
                "{\n"
                "\tstruct soc_mixer_control *mc =\n"
                "\t\t(struct soc_mixer_control *)kcontrol->private_value;\n"
                "\tstruct elliptic_system_configuration_parameter param;\n",
                "int elliptic_calibration_param_put(\n"
                "\tstruct snd_kcontrol *kcontrol,\n"
                "\tstruct snd_ctl_elem_value *ucontrol)\n"
                "{\n"
                "\tstruct soc_mixer_control *mc =\n"
                "\t\t(struct soc_mixer_control *)kcontrol->private_value;\n"
                "\tstruct elliptic_system_configuration_parameter param = {0};\n",
            ),
            (
                "\tcase ELLIPTIC_SYSTEM_CONFIGURATION_CALIBRATION_METHOD:\n"
                "\t\tucontrol->value.integer.value[0] =\n"
                "\t\t\telliptic_system_configuration_cache.calibration_method;\n"
                "\tcase ELLIPTIC_SYSTEM_CONFIGURATION_DEBUG_MODE:\n",
                "\tcase ELLIPTIC_SYSTEM_CONFIGURATION_CALIBRATION_METHOD:\n"
                "\t\tucontrol->value.integer.value[0] =\n"
                "\t\t\telliptic_system_configuration_cache.calibration_method;\n"
                "\t\tbreak;\n"
                "\tcase ELLIPTIC_SYSTEM_CONFIGURATION_DEBUG_MODE:\n",
            ),
            (
                "int elliptic_system_configuration_param_put(\n"
                "\tstruct snd_kcontrol *kcontrol,\n"
                "\tstruct snd_ctl_elem_value *ucontrol)\n"
                "{\n"
                "\tstruct soc_mixer_control *mc =\n"
                "\t\t(struct soc_mixer_control *)kcontrol->private_value;\n"
                "\tstruct elliptic_system_configuration_parameter param;\n",
                "int elliptic_system_configuration_param_put(\n"
                "\tstruct snd_kcontrol *kcontrol,\n"
                "\tstruct snd_ctl_elem_value *ucontrol)\n"
                "{\n"
                "\tstruct soc_mixer_control *mc =\n"
                "\t\t(struct soc_mixer_control *)kcontrol->private_value;\n"
                "\tstruct elliptic_system_configuration_parameter param = {0};\n",
            ),
        ],
    )

    # =========================================================================
    # 11. techpack/audio/dsp/elliptic/elliptic_sysfs.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/elliptic/elliptic_sysfs.c",
        "/* COS17_R9_W3A_ELLIPTIC_SYSFS_FIX */",
        "elliptic_sysfs.c return -EINVAL on oversized sysfs writes, guard NULL buffer, and fix kobject double-put",
        [
            (
                "\tif (calibration_obj == NULL) {\n"
                "\t\tEL_PRINT_E(\"calibration_obj is NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (count > calibration_obj->size) {\n"
                "\t\tEL_PRINT_E(\"write length %zu larger than buffer\", count);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tmemcpy(calibration_obj->buffer, buf, count);\n"
                "\tresult = (ssize_t)count;\n"
                "\treturn result;\n"
                "}\n"
                "\n"
                "static ssize_t calibration_v2_store(struct kobject *dev,\n"
                "\tstruct kobj_attribute *attr, const char *buf, size_t count) {\n"
                "\n"
                "\tssize_t result;\n"
                "\n"
                "\tstruct elliptic_shared_data_block *calibration_obj =\n"
                "\t\telliptic_get_shared_obj(ELLIPTIC_OBJ_ID_CALIBRATION_V2_DATA);\n"
                "\n"
                "\tif (calibration_obj == NULL) {\n"
                "\t\tEL_PRINT_E(\"calibration_obj is NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (count > calibration_obj->size) {\n"
                "\t\tEL_PRINT_E(\"write length %zu larger than buffer\", count);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tmemcpy(calibration_obj->buffer, buf, count);\n"
                "\tresult = (ssize_t)count;\n"
                "\treturn result;\n"
                "}\n"
                "\n"
                "static ssize_t diagnostics_store(struct kobject *dev,\n"
                "\tstruct kobj_attribute *attr, const char *buf, size_t count) {\n"
                "\n"
                "\tssize_t result;\n"
                "\n"
                "\tstruct elliptic_shared_data_block *diagnostics_obj =\n"
                "\t\telliptic_get_shared_obj(ELLIPTIC_OBJ_ID_DIAGNOSTICS_DATA);\n"
                "\n"
                "\tif (diagnostics_obj == NULL) {\n"
                "\t\tEL_PRINT_E(\"diagnostics_obj is NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (count > diagnostics_obj->size) {\n"
                "\t\tEL_PRINT_E(\"write length %zu larger than buffer\", count);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tmemcpy(diagnostics_obj->buffer, buf, count);\n"
                "\tresult = (ssize_t)count;\n"
                "\treturn result;\n"
                "}\n"
                "\n"
                "static ssize_t ml_store(struct kobject *dev,\n"
                "\tstruct kobj_attribute *attr, const char *buf, size_t count) {\n"
                "\n"
                "\tssize_t result;\n"
                "\n"
                "\tstruct elliptic_shared_data_block *ml_obj =\n"
                "\t\telliptic_get_shared_obj(ELLIPTIC_OBJ_ID_ML_DATA);\n"
                "\n"
                "\tif (ml_obj == NULL) {\n"
                "\t\tEL_PRINT_E(\"ml_obj is NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (count > ml_obj->size) {\n"
                "\t\tEL_PRINT_E(\"write length %zu larger than buffer\", count);\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\tif (calibration_obj == NULL || !calibration_obj->buffer) { /* COS17_R9_W3A_ELLIPTIC_SYSFS_FIX */\n"
                "\t\tEL_PRINT_E(\"calibration_obj is NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (count > calibration_obj->size) {\n"
                "\t\tEL_PRINT_E(\"write length %zu larger than buffer\", count);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmemcpy(calibration_obj->buffer, buf, count);\n"
                "\tresult = (ssize_t)count;\n"
                "\treturn result;\n"
                "}\n"
                "\n"
                "static ssize_t calibration_v2_store(struct kobject *dev,\n"
                "\tstruct kobj_attribute *attr, const char *buf, size_t count) {\n"
                "\n"
                "\tssize_t result;\n"
                "\n"
                "\tstruct elliptic_shared_data_block *calibration_obj =\n"
                "\t\telliptic_get_shared_obj(ELLIPTIC_OBJ_ID_CALIBRATION_V2_DATA);\n"
                "\n"
                "\tif (calibration_obj == NULL || !calibration_obj->buffer) {\n"
                "\t\tEL_PRINT_E(\"calibration_obj is NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (count > calibration_obj->size) {\n"
                "\t\tEL_PRINT_E(\"write length %zu larger than buffer\", count);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmemcpy(calibration_obj->buffer, buf, count);\n"
                "\tresult = (ssize_t)count;\n"
                "\treturn result;\n"
                "}\n"
                "\n"
                "static ssize_t diagnostics_store(struct kobject *dev,\n"
                "\tstruct kobj_attribute *attr, const char *buf, size_t count) {\n"
                "\n"
                "\tssize_t result;\n"
                "\n"
                "\tstruct elliptic_shared_data_block *diagnostics_obj =\n"
                "\t\telliptic_get_shared_obj(ELLIPTIC_OBJ_ID_DIAGNOSTICS_DATA);\n"
                "\n"
                "\tif (diagnostics_obj == NULL || !diagnostics_obj->buffer) {\n"
                "\t\tEL_PRINT_E(\"diagnostics_obj is NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (count > diagnostics_obj->size) {\n"
                "\t\tEL_PRINT_E(\"write length %zu larger than buffer\", count);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmemcpy(diagnostics_obj->buffer, buf, count);\n"
                "\tresult = (ssize_t)count;\n"
                "\treturn result;\n"
                "}\n"
                "\n"
                "static ssize_t ml_store(struct kobject *dev,\n"
                "\tstruct kobj_attribute *attr, const char *buf, size_t count) {\n"
                "\n"
                "\tssize_t result;\n"
                "\n"
                "\tstruct elliptic_shared_data_block *ml_obj =\n"
                "\t\telliptic_get_shared_obj(ELLIPTIC_OBJ_ID_ML_DATA);\n"
                "\n"
                "\tif (ml_obj == NULL || !ml_obj->buffer) {\n"
                "\t\tEL_PRINT_E(\"ml_obj is NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (count > ml_obj->size) {\n"
                "\t\tEL_PRINT_E(\"write length %zu larger than buffer\", count);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (err) {\n"
                "\t\tsysfs_create_group_failed = 1;\n"
                "\t\tEL_PRINT_E(\"failed to create sysfs group\");\n"
                "\t\tkobject_put(elliptic_sysfs_kobj);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "void elliptic_cleanup_sysfs(void)\n"
                "{\n"
                "\tkobject_put(elliptic_sysfs_kobj);\n"
                "}\n",
                "\tif (err) {\n"
                "\t\tsysfs_create_group_failed = 1;\n"
                "\t\tEL_PRINT_E(\"failed to create sysfs group\");\n"
                "\t\tkobject_put(elliptic_sysfs_kobj);\n"
                "\t\telliptic_sysfs_kobj = NULL;\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "void elliptic_cleanup_sysfs(void)\n"
                "{\n"
                "\tif (elliptic_sysfs_kobj) {\n"
                "\t\tsysfs_remove_group(elliptic_sysfs_kobj, &elliptic_attr_group);\n"
                "\t\tkobject_put(elliptic_sysfs_kobj);\n"
                "\t\telliptic_sysfs_kobj = NULL;\n"
                "\t}\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 12. techpack/audio/dsp/elliptic/io_modules/msm/elliptic_data_msm_io.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/elliptic/io_modules/msm/elliptic_data_msm_io.c",
        "/* COS17_R9_W3A_ELLIPTIC_MSM_IO_FIX */",
        "elliptic_data_msm_io.c guard data/data_size before int32_t truncation cast",
        [
            (
                "int32_t elliptic_data_io_write(uint32_t message_id, const char *data,\n"
                "\tsize_t data_size)\n"
                "{\n"
                "\tint32_t result = 0;\n"
                "\n"
                "\t/* msm_pcm_routing_acquire_lock(); */\n"
                "\n"
                "\tresult = ultrasound_apr_set_parameter(ELLIPTIC_PORT_ID,\n",
                "int32_t elliptic_data_io_write(uint32_t message_id, const char *data,\n"
                "\tsize_t data_size)\n"
                "{\n"
                "\tint32_t result = 0; /* COS17_R9_W3A_ELLIPTIC_MSM_IO_FIX */\n"
                "\n"
                "\tif (!data || !data_size || data_size > (64 * 1024))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* msm_pcm_routing_acquire_lock(); */\n"
                "\n"
                "\tresult = ultrasound_apr_set_parameter(ELLIPTIC_PORT_ID,\n",
            ),
        ],
    )

    # =========================================================================
    # 13. techpack/audio/dsp/elliptic/io_modules/userspace/elliptic_data_userspace_ctrl.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/elliptic/io_modules/userspace/elliptic_data_userspace_ctrl.c",
        "/* COS17_R9_W3A_ELLIPTIC_US_CTRL_FIX */",
        "elliptic_data_userspace_ctrl.c fix unregister_chrdev mismatch, BUG_ON class, bytes_read bound, and NULL data",
        [
            (
                "\t\t\t\tif (bytes_read > user_buf_length) {\n"
                "\t\t\t\t\tEL_PRINT_E(\n"
                "\t\t\t\t\t\t\"ping buffer size %zu larger than user buffer\",\n"
                "\t\t\t\t\t\tbytes_read);\n"
                "\t\t\t\t\tgoto fail;\n"
                "\t\t\t\t}\n",
                "\t\t\t\tif (bytes_read > ELLIPTIC_MSG_BUF_SIZE || /* COS17_R9_W3A_ELLIPTIC_US_CTRL_FIX */\n"
                "\t\t\t\t    bytes_read > user_buf_length) {\n"
                "\t\t\t\t\tEL_PRINT_E(\n"
                "\t\t\t\t\t\t\"ping buffer size %zu larger than user buffer\",\n"
                "\t\t\t\t\t\tbytes_read);\n"
                "\t\t\t\t\tgoto fail;\n"
                "\t\t\t\t}\n",
            ),
            (
                "void elliptic_userspace_ctrl_driver_exit(void)\n"
                "{\n"
                "\tBUG_ON(elliptic_class == NULL);\n"
                "\tdevice_destroy(elliptic_class, MKDEV(elliptic_userspace_ctrl_major, 0));\n"
                "\tcdev_del(&ctrl_device.cdev);\n"
                "\tunregister_chrdev(elliptic_userspace_ctrl_major,\n"
                "\t\tUSERSPACE_CTRL_IO_DEVICE_NAME);\n"
                "\tup(&ctrl_device.sem);\n"
                "}\n"
                "\n"
                "int32_t elliptic_userspace_ctrl_write(uint32_t message_id,\n"
                "\tconst char *data, size_t data_size){\n"
                "\tuint8_t *pong_buffer;\n"
                "\n"
                "\tif (data_size > ELLIPTIC_MSG_BUF_SIZE) {\n",
                "void elliptic_userspace_ctrl_driver_exit(void)\n"
                "{\n"
                "\tif (elliptic_class)\n"
                "\t\tdevice_destroy(elliptic_class, MKDEV(elliptic_userspace_ctrl_major, 0));\n"
                "\tcdev_del(&ctrl_device.cdev);\n"
                "\tunregister_chrdev_region(MKDEV(elliptic_userspace_ctrl_major, 0), 1);\n"
                "\tup(&ctrl_device.sem);\n"
                "}\n"
                "\n"
                "int32_t elliptic_userspace_ctrl_write(uint32_t message_id,\n"
                "\tconst char *data, size_t data_size){\n"
                "\tuint8_t *pong_buffer;\n"
                "\n"
                "\tif (!data && data_size > 0)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (data_size > ELLIPTIC_MSG_BUF_SIZE) {\n",
            ),
        ],
    )

    # =========================================================================
    # 14. techpack/audio/dsp/elliptic/io_modules/userspace/elliptic_data_userspace_io.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/elliptic/io_modules/userspace/elliptic_data_userspace_io.c",
        "/* COS17_R9_W3A_ELLIPTIC_US_IO_FIX */",
        "elliptic_data_userspace_io.c fix unregister_chrdev mismatch and BUG_ON elliptic_class",
        [
            (
                "void elliptic_userspace_io_driver_exit(void)\n"
                "{\n"
                "\tBUG_ON(elliptic_class == NULL);\n"
                "\tdevice_destroy(elliptic_class, MKDEV(elliptic_userspace_major, 0));\n"
                "\tcdev_del(&io_device.cdev);\n"
                "\tunregister_chrdev(elliptic_userspace_major, USERSPACE_IO_DEVICE_NAME);\n"
                "\tup(&io_device.sem);\n"
                "}\n",
                "void elliptic_userspace_io_driver_exit(void)\n"
                "{\n"
                "\tif (elliptic_class) /* COS17_R9_W3A_ELLIPTIC_US_IO_FIX */\n"
                "\t\tdevice_destroy(elliptic_class, MKDEV(elliptic_userspace_major, 0));\n"
                "\tcdev_del(&io_device.cdev);\n"
                "\tunregister_chrdev_region(MKDEV(elliptic_userspace_major, 0), 1);\n"
                "\tup(&io_device.sem);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 15. techpack/audio/dsp/model_loader.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/model_loader.c",
        "/* COS17_R9_W3A_MODEL_LOADER_FIX */",
        "model_loader.c fix -EBUSY UAF, copy_from_user overflow, global g_client/g_sm concurrency UAF, and len bounds",
        [
            (
                "struct qdsp_data_state g_qdsp_data_state;\n"
                "struct afe_audio_client  *g_client = NULL;\n"
                "struct voice_sound_model g_sm = {0};\n",
                "struct qdsp_data_state g_qdsp_data_state; /* COS17_R9_W3A_MODEL_LOADER_FIX */\n"
                "struct afe_audio_client  *g_client = NULL;\n"
                "struct voice_sound_model g_sm = {0};\n"
                "static DEFINE_MUTEX(voice_model_lock);\n"
                "#define VOICE_MODEL_MAX_LEN (16 * 1024 * 1024)\n",
            ),
            (
                "\tif(sm->data) {\n"
                "\t\tmsm_audio_ion_free(sm->dma_buf);\n"
                "\t}\n"
                "\tsm->dma_buf = NULL;\n"
                "\tsm->data = NULL;\n"
                "\tsm->mem_map_handle = 0;\n"
                "\tsm->phys = 0;\n",
                "\tif (sm->dma_buf) {\n"
                "\t\tmsm_audio_ion_free(sm->dma_buf);\n"
                "\t}\n"
                "\tsm->dma_buf = NULL;\n"
                "\tsm->data = NULL;\n"
                "\tsm->size = 0;\n"
                "\tsm->mem_map_handle = 0;\n"
                "\tsm->phys = 0;\n",
            ),
            (
                "\tif (NULL == sm || NULL == client)\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\tmutex_lock(&client->cmd_lock);\n"
                "\n"
                "\tpr_debug(\"%s: enter\\n\",__func__);\n"
                "\n"
                "\tif (!sm->data) {\n"
                "\t\tsm->size = len;\n"
                "\t\ttotal_mem = PAGE_ALIGN(len);\n"
                "\t\tpr_debug(\"%s: voice sm size %zd Total mem %zd\\n\",\n"
                "\t\t\t\t __func__, len, total_mem);\n"
                "\t\trc = msm_audio_ion_alloc(&sm->dma_buf, total_mem,\n"
                "\t\t\t\t\t\t&sm->phys, &len, &sm->data);\n"
                "\t\tif (rc) {\n"
                "\t\t\tpr_err(\"%s: Audio ION alloc is failed, rc = %d size, %zd\\n\",\n"
                "\t\t\t\t__func__, rc, total_mem);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tpr_err(\"%s: voice sound model busy\\n\", __func__);\n"
                "\t\trc = -EBUSY;\n"
                "\t\tgoto fail;\n"
                "\t}\n",
                "\tif (NULL == sm || NULL == client)\n"
                "\t\treturn -EFAULT;\n"
                "\tif (!len || len > VOICE_MODEL_MAX_LEN)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&client->cmd_lock);\n"
                "\n"
                "\tpr_debug(\"%s: enter\\n\",__func__);\n"
                "\n"
                "\tif (!sm->data) {\n"
                "\t\ttotal_mem = PAGE_ALIGN(len);\n"
                "\t\tpr_debug(\"%s: voice sm size %zd Total mem %zd\\n\",\n"
                "\t\t\t\t __func__, len, total_mem);\n"
                "\t\trc = msm_audio_ion_alloc(&sm->dma_buf, total_mem,\n"
                "\t\t\t\t\t\t&sm->phys, &len, &sm->data);\n"
                "\t\tif (rc) {\n"
                "\t\t\tpr_err(\"%s: Audio ION alloc is failed, rc = %d size, %zd\\n\",\n"
                "\t\t\t\t__func__, rc, total_mem);\n"
                "\t\t\tmutex_unlock(&client->cmd_lock);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\t\tsm->size = len;\n"
                "\t} else {\n"
                "\t\tpr_err(\"%s: voice sound model busy\\n\", __func__);\n"
                "\t\tmutex_unlock(&client->cmd_lock);\n"
                "\t\treturn -EBUSY;\n"
                "\t}\n",
            ),
            (
                "\tif (!sm || !model || !sm->data || !model->data || !client)\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\tif (copy_from_user(sm->data, model->data, model->len)) {\n",
                "\tif (!sm || !model || !sm->data || !model->data || !client)\n"
                "\t\treturn -EFAULT;\n"
                "\tif (!model->len || model->len > sm->size)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (copy_from_user(sm->data, (const void __user *)model->data, model->len)) {\n",
            ),
            (
                "int qdsp_voice_model_data_get(struct snd_kcontrol *kcontrol,\n"
                "                                  struct snd_ctl_elem_value *ucontrol) {\n"
                "        memset(ucontrol->value.bytes.data, 0, sizeof(struct model_info));\n"
                "        ucontrol->value.bytes.data[0] = (char)g_qdsp_data_state.voice_model_state;\n"
                "        return 0;\n"
                "}\n"
                "\n"
                "int qdsp_voice_model_data_put(struct snd_kcontrol *kcontrol,\n"
                "                                  struct snd_ctl_elem_value *ucontrol) {\n"
                "        struct model_info  info;\n"
                "\n"
                "\tmemcpy(&info, (struct model_info*)ucontrol->value.bytes.data, sizeof(struct model_info));\n"
                "        pr_debug(\"%s: data ptr is %x, data len is %d\\n\", __func__,info.data, info.len);\n"
                "\n"
                "\tif (!g_client)\n"
                "\t\tg_client = q6afe_audio_client_alloc(NULL);\n"
                "\tif (!g_client) {\n"
                "\t\tpr_debug(\"%s: Could not allocate memory\\n\", __func__);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "        voice_snd_model_buf_alloc(g_client, &g_sm, info.len);\n"
                "        voice_send_snd_model(&info, g_client, &g_sm);\n"
                "\tvoice_snd_model_buf_free(g_client, &g_sm);\n"
                "\n"
                "\tif (g_client) {\n"
                "\t\tq6afe_audio_client_free(g_client);\n"
                "\t\tg_client = NULL;\n"
                "\t}\n"
                "\n"
                "        return 0;\n"
                "}\n",
                "int qdsp_voice_model_data_get(struct snd_kcontrol *kcontrol,\n"
                "                                  struct snd_ctl_elem_value *ucontrol) {\n"
                "        if (!ucontrol)\n"
                "                return -EINVAL;\n"
                "        memset(ucontrol->value.bytes.data, 0, sizeof(struct model_info));\n"
                "        ucontrol->value.bytes.data[0] = (char)g_qdsp_data_state.voice_model_state;\n"
                "        return 0;\n"
                "}\n"
                "\n"
                "int qdsp_voice_model_data_put(struct snd_kcontrol *kcontrol,\n"
                "                                  struct snd_ctl_elem_value *ucontrol) {\n"
                "        struct model_info  info;\n"
                "        int rc = 0;\n"
                "\n"
                "        if (!ucontrol)\n"
                "                return -EINVAL;\n"
                "\tmemcpy(&info, (struct model_info*)ucontrol->value.bytes.data, sizeof(struct model_info));\n"
                "        pr_debug(\"%s: data ptr is %pK, data len is %u\\n\", __func__, info.data, info.len);\n"
                "        if (!info.data || !info.len || info.len > VOICE_MODEL_MAX_LEN)\n"
                "                return -EINVAL;\n"
                "\n"
                "\tmutex_lock(&voice_model_lock);\n"
                "\tif (!g_client)\n"
                "\t\tg_client = q6afe_audio_client_alloc(NULL);\n"
                "\tif (!g_client) {\n"
                "\t\tpr_debug(\"%s: Could not allocate memory\\n\", __func__);\n"
                "\t\tmutex_unlock(&voice_model_lock);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "        rc = voice_snd_model_buf_alloc(g_client, &g_sm, info.len);\n"
                "        if (!rc) {\n"
                "                rc = voice_send_snd_model(&info, g_client, &g_sm);\n"
                "\t\tvoice_snd_model_buf_free(g_client, &g_sm);\n"
                "        }\n"
                "\n"
                "\tif (g_client) {\n"
                "\t\tq6afe_audio_client_free(g_client);\n"
                "\t\tg_client = NULL;\n"
                "\t}\n"
                "\tmutex_unlock(&voice_model_lock);\n"
                "\n"
                "        return rc;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 16. techpack/audio/dsp/msm_audio_ion.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/msm_audio_ion.c",
        "/* COS17_R9_W3A_MSM_AUDIO_ION_FIX */",
        "msm_audio_ion.c fix dma_buf/vmap/of_node leaks, import_cma ignored map error, alloc dangling ptr, mmap checks, and non-SMMU init",
        [
            (
                "\tif (cma_mem)\n"
                "\t\tcb_dev = msm_audio_ion_data.cb_cma_dev;\n"
                "\telse\n"
                "\t\tcb_dev = msm_audio_ion_data.cb_dev;\n"
                "\n"
                "\t/* Data required per buffer mapping */\n",
                "\tif (cma_mem) /* COS17_R9_W3A_MSM_AUDIO_ION_FIX */\n"
                "\t\tcb_dev = msm_audio_ion_data.cb_cma_dev;\n"
                "\telse\n"
                "\t\tcb_dev = msm_audio_ion_data.cb_dev;\n"
                "\tif (!cb_dev)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\t/* Data required per buffer mapping */\n",
            ),
            (
                "\talloc_data->table = dma_buf_map_attachment(alloc_data->attach,\n"
                "\t\t\t\tDMA_BIDIRECTIONAL);\n"
                "\tif (IS_ERR(alloc_data->table)) {\n"
                "\t\trc = PTR_ERR(alloc_data->table);\n"
                "\t\tdev_err(cb_dev,\n"
                "\t\t\t\"%s: Fail to map attachment, rc = %d\\n\",\n"
                "\t\t\t__func__, rc);\n"
                "\t\tgoto detach_dma_buf;\n"
                "\t}\n",
                "\talloc_data->table = dma_buf_map_attachment(alloc_data->attach,\n"
                "\t\t\t\tDMA_BIDIRECTIONAL);\n"
                "\tif (IS_ERR_OR_NULL(alloc_data->table)) {\n"
                "\t\trc = alloc_data->table ? PTR_ERR(alloc_data->table) : -ENOMEM;\n"
                "\t\tdev_err(cb_dev,\n"
                "\t\t\t\"%s: Fail to map attachment, rc = %d\\n\",\n"
                "\t\t\t__func__, rc);\n"
                "\t\tgoto detach_dma_buf;\n"
                "\t}\n"
                "\tif (!alloc_data->table->sgl) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tdma_buf_unmap_attachment(alloc_data->attach,\n"
                "\t\t\t\t\t alloc_data->table,\n"
                "\t\t\t\t\t DMA_BIDIRECTIONAL);\n"
                "\t\tgoto detach_dma_buf;\n"
                "\t}\n",
            ),
            (
                "\taddr = dma_buf_vmap(dma_buf);\n"
                "\tif (!addr) {\n"
                "\t\tpr_err(\"%s: kernel mapping of dma_buf failed\\n\",\n"
                "\t\t       __func__);\n"
                "\t\tgoto exit;\n"
                "\t}\n",
                "\taddr = dma_buf_vmap(dma_buf);\n"
                "\tif (IS_ERR_OR_NULL(addr)) {\n"
                "\t\tpr_err(\"%s: kernel mapping of dma_buf failed\\n\",\n"
                "\t\t       __func__);\n"
                "\t\tdma_buf_end_cpu_access(dma_buf, DMA_BIDIRECTIONAL);\n"
                "\t\taddr = NULL;\n"
                "\t\tgoto exit;\n"
                "\t}\n",
            ),
            (
                "\t\tif (alloc_data->dma_buf == dma_buf) {\n"
                "\t\t\tvaddr = alloc_data->vaddr;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
                "\t\tif (alloc_data->dma_buf == dma_buf) {\n"
                "\t\t\tvaddr = alloc_data->vaddr;\n"
                "\t\t\talloc_data->vaddr = NULL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
            ),
            (
                "\tmemset(*vaddr, 0, bufsz);\n"
                "\n"
                "err:\n"
                "\treturn rc;\n"
                "}\n",
                "\tmemset(*vaddr, 0, bufsz);\n"
                "\treturn 0;\n"
                "\n"
                "err:\n"
                "\t*dma_buf = NULL;\n"
                "\treturn rc;\n"
                "}\n",
            ),
            (
                "\tif (!phys_addr || !iova_base || !size)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tiova = dma_map_resource(cb_dev, *phys_addr, size,\n",
                "\tif (!phys_addr || !iova_base || !size || !cb_dev)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tiova = dma_map_resource(cb_dev, *phys_addr, size,\n",
            ),
            (
                "\tmsm_audio_dma_buf_map(*dma_buf, paddr, plen, true);\n"
                "\n"
                "\treturn 0;\n",
                "\trc = msm_audio_dma_buf_map(*dma_buf, paddr, plen, true);\n"
                "\tif (rc) {\n"
                "\t\tpr_err(\"%s: failed to map CMA ION buf, rc = %d\\n\", __func__, rc);\n"
                "\t\tgoto err_ion_flag;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n",
            ),
            (
                "int msm_audio_ion_free(struct dma_buf *dma_buf)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (!dma_buf) {\n",
                "int msm_audio_ion_free(struct dma_buf *dma_buf)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(dma_buf)) {\n",
            ),
            (
                "int msm_audio_ion_free_cma(struct dma_buf *dma_buf)\n"
                "{\n"
                "\tif (!dma_buf) {\n",
                "int msm_audio_ion_free_cma(struct dma_buf *dma_buf)\n"
                "{\n"
                "\tif (IS_ERR_OR_NULL(dma_buf)) {\n",
            ),
            (
                "\tunsigned long addr = vma->vm_start;\n"
                "\tunsigned long offset = vma->vm_pgoff * PAGE_SIZE;\n"
                "\tstruct scatterlist *sg;\n"
                "\tunsigned int i;\n"
                "\tstruct page *page;\n"
                "\tint ret = 0;\n"
                "\tbool found = false;\n"
                "\tstruct device *cb_dev = msm_audio_ion_data.cb_dev;\n"
                "\n"
                "\tmutex_lock(&(msm_audio_ion_data.list_mutex));\n",
                "\tunsigned long addr;\n"
                "\tunsigned long offset;\n"
                "\tstruct scatterlist *sg;\n"
                "\tunsigned int i;\n"
                "\tstruct page *page;\n"
                "\tint ret = 0;\n"
                "\tbool found = false;\n"
                "\tstruct device *cb_dev = msm_audio_ion_data.cb_dev;\n"
                "\n"
                "\tif (!abuff || !abuff->dma_buf || !vma ||\n"
                "\t    vma->vm_end <= vma->vm_start ||\n"
                "\t    vma->vm_pgoff > (ULONG_MAX >> PAGE_SHIFT))\n"
                "\t\treturn -EINVAL;\n"
                "\taddr = vma->vm_start;\n"
                "\toffset = vma->vm_pgoff * PAGE_SIZE;\n"
                "\n"
                "\tmutex_lock(&(msm_audio_ion_data.list_mutex));\n",
            ),
            (
                "\tpage = sg_page(table->sgl);\n"
                "\tif (page) {\n"
                "\t\tpr_debug(\"%s: page is NOT null\\n\", __func__);\n"
                "\t\tfor_each_sg(table->sgl, sg, table->nents, i) {\n"
                "\t\t\tunsigned long remainder = vma->vm_end - addr;\n"
                "\t\t\tunsigned long len = sg->length;\n"
                "\n"
                "\t\t\tpage = sg_page(sg);\n"
                "\n"
                "\t\t\tif (offset >= len) {\n"
                "\t\t\t\toffset -= len;\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t} else if (offset) {\n"
                "\t\t\t\tpage += offset / PAGE_SIZE;\n"
                "\t\t\t\tlen -= offset;\n"
                "\t\t\t\toffset = 0;\n"
                "\t\t\t}\n"
                "\t\t\tlen = min(len, remainder);\n"
                "\t\t\tpr_debug(\"vma=%pK, addr=%x len=%ld vm_start=%x vm_end=%x vm_page_prot=%lu\\n\",\n"
                "\t\t\t\tvma, (unsigned int)addr, len,\n"
                "\t\t\t\t(unsigned int)vma->vm_start,\n"
                "\t\t\t\t(unsigned int)vma->vm_end,\n"
                "\t\t\t\t(unsigned long)pgprot_val(vma->vm_page_prot));\n"
                "\t\t\tremap_pfn_range(vma, addr, page_to_pfn(page), len,\n"
                "\t\t\t\t\tvma->vm_page_prot);\n"
                "\t\t\taddr += len;\n"
                "\t\t\tif (addr >= vma->vm_end)\n"
                "\t\t\t\treturn 0;\n"
                "\t\t}\n",
                "\tif (!table || !table->sgl)\n"
                "\t\treturn -EINVAL;\n"
                "\tpage = sg_page(table->sgl);\n"
                "\tif (page) {\n"
                "\t\tpr_debug(\"%s: page is NOT null\\n\", __func__);\n"
                "\t\tfor_each_sg(table->sgl, sg, table->nents, i) {\n"
                "\t\t\tunsigned long remainder = vma->vm_end - addr;\n"
                "\t\t\tunsigned long len = sg->length;\n"
                "\n"
                "\t\t\tpage = sg_page(sg);\n"
                "\t\t\tif (!page) {\n"
                "\t\t\t\tret = -EINVAL;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (offset >= len) {\n"
                "\t\t\t\toffset -= len;\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t} else if (offset) {\n"
                "\t\t\t\tpage += offset / PAGE_SIZE;\n"
                "\t\t\t\tlen -= offset;\n"
                "\t\t\t\toffset = 0;\n"
                "\t\t\t}\n"
                "\t\t\tlen = min(len, remainder);\n"
                "\t\t\tpr_debug(\"vma=%pK, addr=%x len=%ld vm_start=%x vm_end=%x vm_page_prot=%lu\\n\",\n"
                "\t\t\t\tvma, (unsigned int)addr, len,\n"
                "\t\t\t\t(unsigned int)vma->vm_start,\n"
                "\t\t\t\t(unsigned int)vma->vm_end,\n"
                "\t\t\t\t(unsigned long)pgprot_val(vma->vm_page_prot));\n"
                "\t\t\tret = remap_pfn_range(vma, addr, page_to_pfn(page), len,\n"
                "\t\t\t\t\tvma->vm_page_prot);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\taddr += len;\n"
                "\t\t\tif (addr >= vma->vm_end)\n"
                "\t\t\t\treturn 0;\n"
                "\t\t}\n",
            ),
            (
                "\tif (!abuff) {\n"
                "\t\tpr_err(\"%s: Invalid params: %pK\\n\", __func__, abuff);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!abuff || IS_ERR_OR_NULL(abuff->dma_buf)) {\n"
                "\t\tpr_err(\"%s: Invalid params: %pK\\n\", __func__, abuff);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\t\tdefault:\n"
                "\t\t\tpr_err(\"%s: Invalid cache operation %d\\n\",\n"
                "\t\t\t       __func__, cache_op);\n"
                "\t\t}\n",
                "\t\tdefault:\n"
                "\t\t\tpr_err(\"%s: Invalid cache operation %d\\n\",\n"
                "\t\t\t       __func__, cache_op);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t}\n",
            ),
            (
                "\tif (!smmu_enabled) {\n"
                "\t\tdev_dbg(dev, \"%s: SMMU is Disabled\\n\", __func__);\n"
                "\t\tgoto exit;\n"
                "\t}\n",
                "\tif (!smmu_enabled) {\n"
                "\t\tdev_dbg(dev, \"%s: SMMU is Disabled\\n\", __func__);\n"
                "\t\trc = msm_audio_smmu_init(dev);\n"
                "\t\tgoto exit;\n"
                "\t}\n",
            ),
            (
                "\trc = of_parse_phandle_with_args(dev->of_node, \"iommus\",\n"
                "\t\t\t\t\t\"#iommu-cells\", 0, &iommuspec);\n"
                "\tif (rc)\n"
                "\t\tdev_err(dev, \"%s: could not get smmu SID, ret = %d\\n\",\n"
                "\t\t\t__func__, rc);\n"
                "\telse\n"
                "\t\tsmmu_sid = (iommuspec.args[0] & smmu_sid_mask);\n",
                "\trc = of_parse_phandle_with_args(dev->of_node, \"iommus\",\n"
                "\t\t\t\t\t\"#iommu-cells\", 0, &iommuspec);\n"
                "\tif (rc) {\n"
                "\t\tdev_err(dev, \"%s: could not get smmu SID, ret = %d\\n\",\n"
                "\t\t\t__func__, rc);\n"
                "\t} else {\n"
                "\t\tif (iommuspec.args_count > 0)\n"
                "\t\t\tsmmu_sid = (iommuspec.args[0] & smmu_sid_mask);\n"
                "\t\tof_node_put(iommuspec.np);\n"
                "\t}\n",
            ),
            (
                "exit:\n"
                "\tif (!rc)\n"
                "\t\tmsm_audio_ion_data.device_status |= MSM_AUDIO_ION_PROBED;\n"
                "\n"
                "\tmsm_audio_ion_data.cb_dev = dev;\n",
                "exit:\n"
                "\tif (!rc) {\n"
                "\t\tmsm_audio_ion_data.cb_dev = dev;\n"
                "\t\tmsm_audio_ion_data.device_status |= MSM_AUDIO_ION_PROBED;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 17. techpack/audio/dsp/q6adm.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/q6adm.c",
        "/* COS17_R9_W3A_Q6ADM_FIX */",
        "q6adm.c fix ADM_PP_EVENT heap overflow, copp_idx/fe_id/chmixer/ec_ref/topo OOB, wait condition, atomic_dec_if_positive, and leaks",
        [
            (
                "\tif (port_idx < 0) {\n"
                "\t\tpr_err(\"%s: Invalid port_id %#x\\n\", __func__, port_id);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tsz = sizeof(struct apr_hdr) + param_size;\n",
                "\tif (port_idx < 0) { /* COS17_R9_W3A_Q6ADM_FIX */\n"
                "\t\tpr_err(\"%s: Invalid port_id %#x\\n\", __func__, port_id);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (copp_idx < 0 || copp_idx >= MAX_COPPS_PER_PORT ||\n"
                "\t    !data || param_size <= 0 ||\n"
                "\t    (u32)param_size > U16_MAX - sizeof(struct apr_hdr))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsz = sizeof(struct apr_hdr) + param_size;\n",
            ),
            (
                "\tif (port_idx < 0 || copp_idx >= MAX_COPPS_PER_PORT) {\n"
                "\t\tpr_err(\"%s: Invalid port: 0x%x copp id: 0x%x\",\n",
                "\tif (port_idx < 0 || copp_idx < 0 || copp_idx >= MAX_COPPS_PER_PORT) {\n"
                "\t\tpr_err(\"%s: Invalid port: 0x%x copp id: 0x%x\",\n",
            ),
            (
                "\tif (channel_index > ch_mixer->output_channel) {\n"
                "\t\tpr_err(\"%s: channel index %d is larger than output_channel %d\\n\",\n"
                "\t\t\t __func__, channel_index, ch_mixer->output_channel);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < ch_mixer->output_channel; i++) {\n"
                "\t\tpr_debug(\"%s: weight for output %d:\", __func__, i);\n"
                "\t\tfor (j = 0; j < ADM_MAX_CHANNELS; j++)\n"
                "\t\t\tpr_debug(\" %d\",\n"
                "\t\t\t\tch_mixer->channel_weight[i][j]);\n"
                "\t\tpr_debug(\"\\n\");\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < channel_index; ++i)\n"
                "\t\tstart_index += ch_mixer->input_channels[i];\n",
                "\tif (channel_index < 0 || channel_index >= ADM_MAX_CHANNELS ||\n"
                "\t    ch_mixer->output_channel <= 0 ||\n"
                "\t    ch_mixer->output_channel > ADM_MAX_CHANNELS ||\n"
                "\t    channel_index > ch_mixer->output_channel ||\n"
                "\t    ch_mixer->input_channels[channel_index] < 0 ||\n"
                "\t    ch_mixer->input_channels[channel_index] > ADM_MAX_CHANNELS) {\n"
                "\t\tpr_err(\"%s: invalid channel_index %d or output_channel %d\\n\",\n"
                "\t\t\t __func__, channel_index, ch_mixer->output_channel);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < ch_mixer->output_channel; i++) {\n"
                "\t\tpr_debug(\"%s: weight for output %d:\", __func__, i);\n"
                "\t\tfor (j = 0; j < ADM_MAX_CHANNELS; j++)\n"
                "\t\t\tpr_debug(\" %d\",\n"
                "\t\t\t\tch_mixer->channel_weight[i][j]);\n"
                "\t\tpr_debug(\"\\n\");\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < channel_index; ++i) {\n"
                "\t\tif (ch_mixer->input_channels[i] < 0 ||\n"
                "\t\t    ch_mixer->input_channels[i] > ADM_MAX_CHANNELS - start_index)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tstart_index += ch_mixer->input_channels[i];\n"
                "\t}\n"
                "\tif (ch_mixer->input_channels[channel_index] >\n"
                "\t    ADM_MAX_CHANNELS - start_index)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tif (port_idx < 0) {\n"
                "\t\tpr_err(\"%s: Invalid port_id %#x\\n\", __func__, port_id);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * First 8 bytes are 4 bytes as rule number, 2 bytes as output\n",
                "\tif (port_idx < 0 || !ch_mixer ||\n"
                "\t    copp_idx < 0 || copp_idx >= MAX_COPPS_PER_PORT ||\n"
                "\t    channel_index < 0 || channel_index >= ADM_MAX_CHANNELS ||\n"
                "\t    ch_mixer->output_channel <= 0 ||\n"
                "\t    ch_mixer->output_channel > ADM_MAX_CHANNELS ||\n"
                "\t    ch_mixer->input_channels[channel_index] <= 0 ||\n"
                "\t    ch_mixer->input_channels[channel_index] > ADM_MAX_CHANNELS) {\n"
                "\t\tpr_err(\"%s: Invalid ch_mixer params port_id %#x\\n\", __func__, port_id);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (ch_mixer->override_in_ch_map &&\n"
                "\t    (ch_mixer->input_channel < 0 ||\n"
                "\t     ch_mixer->input_channel > ch_mixer->input_channels[channel_index] ||\n"
                "\t     ch_mixer->input_channel > ADM_MAX_CHANNELS))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/*\n"
                "\t * First 8 bytes are 4 bytes as rule number, 2 bytes as output\n",
            ),
            (
                "\tport_idx = adm_validate_and_get_port_index(port_id);\n"
                "\tif (port_idx < 0) {\n"
                "\t\tpr_err(\"%s: Invalid port_id 0x%x\\n\", __func__, port_id);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tsz = sizeof(struct adm_cmd_set_pspd_mtmx_strtr_params_v5) +\n",
                "\tport_idx = adm_validate_and_get_port_index(port_id);\n"
                "\tif (port_idx < 0 || copp_idx < 0 || copp_idx >= MAX_COPPS_PER_PORT ||\n"
                "\t    !params || !params_length ||\n"
                "\t    params_length > U16_MAX -\n"
                "\t\tsizeof(struct adm_cmd_set_pspd_mtmx_strtr_params_v5)) {\n"
                "\t\tpr_err(\"%s: Invalid params port_id 0x%x\\n\", __func__, port_id);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tsz = sizeof(struct adm_cmd_set_pspd_mtmx_strtr_params_v5) +\n",
            ),
            (
                "\tport_idx = adm_validate_and_get_port_index(port_id);\n"
                "\tif (port_idx < 0) {\n"
                "\t\tpr_err(\"%s: Invalid port_id 0x%x\\n\", __func__, port_id);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tsz = sizeof(struct adm_cmd_set_pspd_mtmx_strtr_params_v6) +\n",
                "\tport_idx = adm_validate_and_get_port_index(port_id);\n"
                "\tif (port_idx < 0 || copp_idx < 0 || copp_idx >= MAX_COPPS_PER_PORT ||\n"
                "\t    !params || !params_length ||\n"
                "\t    params_length > U16_MAX -\n"
                "\t\tsizeof(struct adm_cmd_set_pspd_mtmx_strtr_params_v6)) {\n"
                "\t\tpr_err(\"%s: Invalid params port_id 0x%x\\n\", __func__, port_id);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tsz = sizeof(struct adm_cmd_set_pspd_mtmx_strtr_params_v6) +\n",
            ),
            (
                "\t/* Wait for the callback */\n"
                "\trc = wait_event_timeout(this_adm.copp.wait[port_idx][copp_idx],\n"
                "\t\t\t\tatomic_read(&this_adm.copp.stat\n"
                "\t\t\t\t[port_idx][copp_idx]),\n"
                "\t\t\t\tmsecs_to_jiffies(TIMEOUT_MS));\n",
                "\t/* Wait for the callback */\n"
                "\trc = wait_event_timeout(this_adm.copp.wait[port_idx][copp_idx],\n"
                "\t\t\t\tatomic_read(&this_adm.copp.stat\n"
                "\t\t\t\t[port_idx][copp_idx]) >= 0,\n"
                "\t\t\t\tmsecs_to_jiffies(TIMEOUT_MS));\n",
            ),
            (
                "\tint32_t time_out = msecs_to_jiffies(TIMEOUT_MS);\n"
                "\twait = &this_adm.copp.wait[port_idx][copp_idx];\n"
                "\n"
                "\tif (!wait)\n"
                "\t\treturn -EINVAL;\n",
                "\tint32_t time_out = msecs_to_jiffies(TIMEOUT_MS);\n"
                "\n"
                "\tif (!data || port_idx < 0 || port_idx >= AFE_MAX_PORTS ||\n"
                "\t    copp_idx < 0 || copp_idx >= MAX_COPPS_PER_PORT)\n"
                "\t\treturn -EINVAL;\n"
                "\twait = &this_adm.copp.wait[port_idx][copp_idx];\n",
            ),
            (
                "\t/* Only add params_size in inband case */\n"
                "\tsize = sizeof(struct adm_cmd_set_pp_params);\n"
                "\tif (param_data != NULL)\n"
                "\t\tsize += param_size;\n",
                "\t/* Only add params_size in inband case */\n"
                "\tsize = sizeof(struct adm_cmd_set_pp_params);\n"
                "\tif (param_data != NULL) {\n"
                "\t\tif (param_size > U16_MAX - sizeof(struct adm_cmd_set_pp_params))\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tsize += param_size;\n"
                "\t}\n",
            ),
            (
                "\ttotal_size = sizeof(union param_hdrs) + param_hdr.param_size;\n"
                "\tpacked_data = kzalloc(total_size, GFP_KERNEL);\n",
                "\tif (param_hdr.param_size > U16_MAX - sizeof(union param_hdrs))\n"
                "\t\treturn -EINVAL;\n"
                "\ttotal_size = sizeof(union param_hdrs) + param_hdr.param_size;\n"
                "\tpacked_data = kzalloc(total_size, GFP_KERNEL);\n",
            ),
            (
                "\tret = adm_apr_send_pkt((uint32_t *) &adm_get_params,\n"
                "\t\t\t&this_adm.copp.wait[port_idx][copp_idx],\n"
                "\t\t\tport_idx, copp_idx, adm_get_params.apr_hdr.opcode);\n"
                "\n"
                "\t/* Copy data to caller if sent in band */\n"
                "\tif (!returned_param_data) {\n"
                "\t\tpr_debug(\"%s: Received NULL pointer for param destination, not copying payload\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tidx = ADM_GET_PARAMETER_LENGTH * copp_idx;\n"
                "\treturned_param_size = adm_get_parameters[idx];\n"
                "\tif (returned_param_size < 0 ||\n"
                "\t    returned_param_size + idx + 1 > get_param_array_sz) {\n",
                "\tret = adm_apr_send_pkt((uint32_t *) &adm_get_params,\n"
                "\t\t\t&this_adm.copp.wait[port_idx][copp_idx],\n"
                "\t\t\tport_idx, copp_idx, adm_get_params.apr_hdr.opcode);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\t/* Copy data to caller if sent in band */\n"
                "\tif (!returned_param_data) {\n"
                "\t\tpr_debug(\"%s: Received NULL pointer for param destination, not copying payload\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tidx = ADM_GET_PARAMETER_LENGTH * copp_idx;\n"
                "\treturned_param_size = adm_get_parameters[idx];\n"
                "\tif (returned_param_size < 0 ||\n"
                "\t    returned_param_size > ADM_GET_PARAMETER_LENGTH - 1 ||\n"
                "\t    returned_param_size > get_param_array_sz - idx - 1) {\n",
            ),
            (
                "\tif (copp_idx < 0 || copp_idx >= MAX_COPPS_PER_PORT) {\n"
                "\t\tpr_err(\"%s: Invalid copp_num: %d\\n\", __func__, copp_idx);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmemset(&adm_get_module_list, 0, sizeof(adm_get_module_list));\n",
                "\tif (copp_idx < 0 || copp_idx >= MAX_COPPS_PER_PORT ||\n"
                "\t    param_length < 0) {\n"
                "\t\tpr_err(\"%s: Invalid copp_num %d or param_length %d\\n\",\n"
                "\t\t       __func__, copp_idx, param_length);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmemset(&adm_get_module_list, 0, sizeof(adm_get_module_list));\n",
            ),
            (
                "\t\tfor (i = 1; i <= num_modules; i += 2) {\n"
                "\t\t\tpr_debug(\"module = 0x%x instance = 0x%x\\n\",\n"
                "\t\t\t\t returned_params[i], returned_params[i + 1]);\n"
                "\t\t}\n",
                "\t\tfor (i = 1; i + 1 < (int)(list_size / sizeof(int32_t)); i += 2) {\n"
                "\t\t\tpr_debug(\"module = 0x%x instance = 0x%x\\n\",\n"
                "\t\t\t\t returned_params[i], returned_params[i + 1]);\n"
                "\t\t}\n",
            ),
            (
                "\tpayload = data->payload;\n"
                "\n"
                "\tif (data->payload_size >= 8)\n",
                "\tpayload = data->payload;\n"
                "\tif (!payload)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (data->payload_size >= 8)\n",
            ),
            (
                "int adm_set_multi_ch_map(char *channel_map, int path)\n"
                "{\n"
                "\tint idx;\n"
                "\n"
                "\tif (path == ADM_PATH_PLAYBACK) {\n",
                "int adm_set_multi_ch_map(char *channel_map, int path)\n"
                "{\n"
                "\tint idx;\n"
                "\n"
                "\tif (!channel_map)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (path == ADM_PATH_PLAYBACK) {\n",
            ),
            (
                "int adm_get_multi_ch_map(char *channel_map, int path)\n"
                "{\n"
                "\tint idx;\n"
                "\n"
                "\tif (path == ADM_PATH_PLAYBACK) {\n",
                "int adm_get_multi_ch_map(char *channel_map, int path)\n"
                "{\n"
                "\tint idx;\n"
                "\n"
                "\tif (!channel_map)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (path == ADM_PATH_PLAYBACK) {\n",
            ),
            (
                "void adm_set_port_multi_ch_map(char *channel_map, int port_id)\n"
                "{\n"
                "\tint port_idx;\n"
                "\n"
                "\tport_id = q6audio_convert_virtual_to_portid(port_id);\n",
                "void adm_set_port_multi_ch_map(char *channel_map, int port_id)\n"
                "{\n"
                "\tint port_idx;\n"
                "\n"
                "\tif (!channel_map)\n"
                "\t\treturn;\n"
                "\n"
                "\tport_id = q6audio_convert_virtual_to_portid(port_id);\n",
            ),
            (
                "\tu32 *param_data = NULL;\n"
                "\tint data_size = 0;\n"
                "\tint struct_size = 0;\n"
                "\n"
                "\tif (payload == NULL) {\n"
                "\t\tpr_err(\"%s: Payload is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tu32 *param_data = NULL;\n"
                "\tu32 data_size = 0;\n"
                "\tu32 struct_size = 0;\n"
                "\n"
                "\tif (payload == NULL || idx >= ARRAY_SIZE(adm_get_parameters)) {\n"
                "\t\tpr_err(\"%s: Payload is NULL or invalid idx %u\\n\", __func__, idx);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif ((payload_size >= struct_size + data_size) &&\n"
                "\t    (ARRAY_SIZE(adm_get_parameters) > idx) &&\n"
                "\t    (ARRAY_SIZE(adm_get_parameters) > idx + 1 + data_size)) {\n",
                "\tif (param_data &&\n"
                "\t    payload_size >= struct_size &&\n"
                "\t    data_size <= payload_size - struct_size &&\n"
                "\t    (size_t)data_size <= (ADM_GET_PARAMETER_LENGTH - 1) *\n"
                "\t\t\t\t sizeof(*adm_get_parameters) &&\n"
                "\t    (size_t)data_size <= (ARRAY_SIZE(adm_get_parameters) - idx - 1) *\n"
                "\t\t\t\t sizeof(*adm_get_parameters)) {\n",
            ),
            (
                "\t} else if (copp_idx < 0 || copp_idx >= MAX_COPPS_PER_PORT) {\n"
                "\t\tpr_err(\"%s: Invalid COPP index %d\\n\", __func__, copp_idx);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tidx = ADM_GET_TOPO_MODULE_INSTANCE_LIST_LENGTH * copp_idx;\n"
                "\tfill_list = adm_module_topo_list + idx;\n"
                "\t*fill_list++ = num_modules;\n"
                "\tfor (i = 0; i < num_modules; i++) {\n"
                "\t\tif (j > payload_size / sizeof(u32)) {\n"
                "\t\t\tpr_err(\"%s: Invalid number of modules specified %d\\n\",\n"
                "\t\t\t       __func__, num_modules);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n",
                "\t} else if (copp_idx < 0 || copp_idx >= MAX_COPPS_PER_PORT ||\n"
                "\t\t   num_modules > MAX_MODULES_IN_TOPO) {\n"
                "\t\tpr_err(\"%s: Invalid COPP index %d or num_modules %u\\n\",\n"
                "\t\t       __func__, copp_idx, num_modules);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tidx = ADM_GET_TOPO_MODULE_INSTANCE_LIST_LENGTH * copp_idx;\n"
                "\tfill_list = adm_module_topo_list + idx;\n"
                "\t*fill_list++ = num_modules;\n"
                "\tfor (i = 0; i < num_modules; i++) {\n"
                "\t\tu32 words_needed =\n"
                "\t\t\t(opcode == ADM_CMDRSP_GET_PP_TOPO_MODULE_LIST_V2) ? 2 : 1;\n"
                "\n"
                "\t\tif ((u32)j + words_needed > payload_size / sizeof(u32)) {\n"
                "\t\t\tpr_err(\"%s: Invalid number of modules specified %d\\n\",\n"
                "\t\t\t       __func__, num_modules);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n",
            ),
            (
                "\tmutex_lock(&this_adm.cal_data\n"
                "\t\t[ADM_CUSTOM_TOP_CAL]->lock);\n"
                "\tthis_adm.set_custom_topology = 1;\n"
                "\tmutex_unlock(&this_adm.cal_data[\n"
                "\t\tADM_CUSTOM_TOP_CAL]->lock);\n"
                "\trtac_clear_mapping(ADM_RTAC_CAL);\n"
                "\t/*\n"
                "\t * Free the ION memory and clear the map handles\n"
                "\t * for Source Tracking\n"
                "\t */\n"
                "\tif (this_adm.sourceTrackingData.memmap.paddr != 0) {\n"
                "\t\tmsm_audio_ion_free(\n"
                "\t\t\tthis_adm.sourceTrackingData.dma_buf);\n",
                "\tif (this_adm.cal_data[ADM_CUSTOM_TOP_CAL]) {\n"
                "\t\tmutex_lock(&this_adm.cal_data\n"
                "\t\t\t[ADM_CUSTOM_TOP_CAL]->lock);\n"
                "\t\tthis_adm.set_custom_topology = 1;\n"
                "\t\tmutex_unlock(&this_adm.cal_data[\n"
                "\t\t\tADM_CUSTOM_TOP_CAL]->lock);\n"
                "\t}\n"
                "\trtac_clear_mapping(ADM_RTAC_CAL);\n"
                "\t/*\n"
                "\t * Free the ION memory and clear the map handles\n"
                "\t * for Source Tracking\n"
                "\t */\n"
                "\tif (this_adm.sourceTrackingData.memmap.paddr != 0) {\n"
                "\t\tif (this_adm.sourceTrackingData.dma_buf)\n"
                "\t\t\tmsm_audio_ion_free(\n"
                "\t\t\t\tthis_adm.sourceTrackingData.dma_buf);\n",
            ),
            (
                "\tif (data->payload_size >= sizeof(uint32_t)) {\n",
                "\tif (payload && data->payload_size >= sizeof(uint32_t)) {\n",
            ),
            (
                "\t\tcase ADM_CMDRSP_SHARED_MEM_MAP_REGIONS:\n"
                "\t\t\tpr_debug(\"%s: ADM_CMDRSP_SHARED_MEM_MAP_REGIONS\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\tatomic_set(&this_adm.mem_map_handles[\n"
                "\t\t\t\t   atomic_read(&this_adm.mem_map_index)],\n"
                "\t\t\t\t   *payload);\n"
                "\t\t\tatomic_set(&this_adm.adm_stat, 0);\n"
                "\t\t\twake_up(&this_adm.adm_wait);\n"
                "\t\t\tbreak;\n",
                "\t\tcase ADM_CMDRSP_SHARED_MEM_MAP_REGIONS: {\n"
                "\t\t\tint map_idx = atomic_read(&this_adm.mem_map_index);\n"
                "\n"
                "\t\t\tpr_debug(\"%s: ADM_CMDRSP_SHARED_MEM_MAP_REGIONS\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\tif (map_idx >= 0 && map_idx < ADM_MEM_MAP_INDEX_MAX)\n"
                "\t\t\t\tatomic_set(&this_adm.mem_map_handles[map_idx],\n"
                "\t\t\t\t\t   *payload);\n"
                "\t\t\tatomic_set(&this_adm.adm_stat, 0);\n"
                "\t\t\twake_up(&this_adm.adm_wait);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
            ),
            (
                "\t\t\tpayload_size = data->payload_size;\n"
                "\t\t\tpp_event_package = kzalloc(payload_size\n"
                "\t\t\t\t\t+ sizeof(struct msm_adsp_event_data)\n"
                "\t\t\t\t\t, GFP_ATOMIC);\n",
                "\t\t\tpayload_size = data->payload_size;\n"
                "\t\t\tif (payload_size > (64 * 1024))\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\tpp_event_package = kzalloc(payload_size\n"
                "\t\t\t\t\t+ sizeof(struct msm_adsp_event_data)\n"
                "\t\t\t\t\t+ sizeof(struct adm_usr_info)\n"
                "\t\t\t\t\t, GFP_ATOMIC);\n",
            ),
            (
                "\tpr_debug(\"%s:\\n\", __func__);\n"
                "\tif (this_adm.apr == NULL) {\n"
                "\t\tthis_adm.apr = apr_register(\"ADSP\", \"ADM\", adm_callback,\n"
                "\t\t\t\t\t\t0xFFFFFFFF, &this_adm);\n"
                "\t\tif (this_adm.apr == NULL) {\n"
                "\t\t\tpr_err(\"%s: Unable to register ADM\\n\", __func__);\n"
                "\t\t\tret = -ENODEV;\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\trtac_set_adm_handle(this_adm.apr);\n"
                "\t}\n"
                "\n"
                "\tcmd_size = sizeof(struct avs_cmd_shared_mem_map_regions)\n",
                "\tpr_debug(\"%s:\\n\", __func__);\n"
                "\tif (!buf_add || !bufsz || !bufcnt || bufcnt > 255)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (this_adm.apr == NULL) {\n"
                "\t\tthis_adm.apr = apr_register(\"ADSP\", \"ADM\", adm_callback,\n"
                "\t\t\t\t\t\t0xFFFFFFFF, &this_adm);\n"
                "\t\tif (this_adm.apr == NULL) {\n"
                "\t\t\tpr_err(\"%s: Unable to register ADM\\n\", __func__);\n"
                "\t\t\tret = -ENODEV;\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\trtac_set_adm_handle(this_adm.apr);\n"
                "\t}\n"
                "\n"
                "\tcmd_size = sizeof(struct avs_cmd_shared_mem_map_regions)\n",
            ),
            (
                "static int adm_memory_unmap_regions(void)\n"
                "{\n"
                "\tstruct  avs_cmd_shared_mem_unmap_regions unmap_regions;\n"
                "\tint     ret = 0;\n"
                "\n"
                "\tpr_debug(\"%s:\\n\", __func__);\n"
                "\tif (this_adm.apr == NULL) {\n"
                "\t\tpr_err(\"%s: APR handle NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tunmap_regions.hdr.hdr_field = APR_HDR_FIELD(APR_MSG_TYPE_SEQ_CMD,\n"
                "\t\t\t\t\t\tAPR_HDR_LEN(APR_HDR_SIZE),\n"
                "\t\t\t\t\t\t\tAPR_PKT_VER);\n"
                "\tunmap_regions.hdr.pkt_size = sizeof(unmap_regions);\n"
                "\tunmap_regions.hdr.src_port = 0;\n"
                "\tunmap_regions.hdr.dest_port = 0;\n"
                "\tunmap_regions.hdr.token = 0;\n"
                "\tunmap_regions.hdr.opcode = ADM_CMD_SHARED_MEM_UNMAP_REGIONS;\n"
                "\tunmap_regions.mem_map_handle = atomic_read(&this_adm.\n"
                "\t\tmem_map_handles[atomic_read(&this_adm.mem_map_index)]);\n",
                "static int adm_memory_unmap_regions(void)\n"
                "{\n"
                "\tstruct  avs_cmd_shared_mem_unmap_regions unmap_regions;\n"
                "\tint     ret = 0;\n"
                "\tint     map_idx;\n"
                "\n"
                "\tpr_debug(\"%s:\\n\", __func__);\n"
                "\tif (this_adm.apr == NULL) {\n"
                "\t\tpr_err(\"%s: APR handle NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tmap_idx = atomic_read(&this_adm.mem_map_index);\n"
                "\tif (map_idx < 0 || map_idx >= ADM_MEM_MAP_INDEX_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tunmap_regions.hdr.hdr_field = APR_HDR_FIELD(APR_MSG_TYPE_SEQ_CMD,\n"
                "\t\t\t\t\t\tAPR_HDR_LEN(APR_HDR_SIZE),\n"
                "\t\t\t\t\t\t\tAPR_PKT_VER);\n"
                "\tunmap_regions.hdr.pkt_size = sizeof(unmap_regions);\n"
                "\tunmap_regions.hdr.src_port = 0;\n"
                "\tunmap_regions.hdr.dest_port = 0;\n"
                "\tunmap_regions.hdr.token = 0;\n"
                "\tunmap_regions.hdr.opcode = ADM_CMD_SHARED_MEM_UNMAP_REGIONS;\n"
                "\tunmap_regions.mem_map_handle = atomic_read(&this_adm.\n"
                "\t\tmem_map_handles[map_idx]);\n",
            ),
            (
                "\t\t\taudproc_cal_info = cal_block->cal_info;\n"
                "\t\t\tif ((audproc_cal_info->path == path) &&\n"
                "\t\t\t    (cal_block->cal_data.size > 0))\n"
                "\t\t\t\treturn cal_block;\n"
                "\t\t} else if (cal_index == ADM_AUDVOL_CAL) {\n"
                "\t\t\taudvol_cal_info = cal_block->cal_info;\n"
                "\t\t\tif ((audvol_cal_info->path == path) &&\n"
                "\t\t\t    (cal_block->cal_data.size > 0))\n"
                "\t\t\t\treturn cal_block;\n",
                "\t\t\taudproc_cal_info = cal_block->cal_info;\n"
                "\t\t\tif (audproc_cal_info &&\n"
                "\t\t\t    (audproc_cal_info->path == path) &&\n"
                "\t\t\t    (cal_block->cal_data.size > 0))\n"
                "\t\t\t\treturn cal_block;\n"
                "\t\t} else if (cal_index == ADM_AUDVOL_CAL) {\n"
                "\t\t\taudvol_cal_info = cal_block->cal_info;\n"
                "\t\t\tif (audvol_cal_info &&\n"
                "\t\t\t    (audvol_cal_info->path == path) &&\n"
                "\t\t\t    (cal_block->cal_data.size > 0))\n"
                "\t\t\t\treturn cal_block;\n",
            ),
            (
                "\t\t\taudproc_cal_info = cal_block->cal_info;\n"
                "\t\t\tif ((audproc_cal_info->path == path) &&\n"
                "\t\t\t    (audproc_cal_info->app_type == app_type) &&\n"
                "\t\t\t    (cal_block->cal_data.size > 0))\n"
                "\t\t\t\treturn cal_block;\n"
                "\t\t} else if (cal_index == ADM_AUDVOL_CAL) {\n"
                "\t\t\taudvol_cal_info = cal_block->cal_info;\n"
                "\t\t\tif ((audvol_cal_info->path == path) &&\n"
                "\t\t\t    (audvol_cal_info->app_type == app_type) &&\n"
                "\t\t\t    (cal_block->cal_data.size > 0))\n"
                "\t\t\t\treturn cal_block;\n",
                "\t\t\taudproc_cal_info = cal_block->cal_info;\n"
                "\t\t\tif (audproc_cal_info &&\n"
                "\t\t\t    (audproc_cal_info->path == path) &&\n"
                "\t\t\t    (audproc_cal_info->app_type == app_type) &&\n"
                "\t\t\t    (cal_block->cal_data.size > 0))\n"
                "\t\t\t\treturn cal_block;\n"
                "\t\t} else if (cal_index == ADM_AUDVOL_CAL) {\n"
                "\t\t\taudvol_cal_info = cal_block->cal_info;\n"
                "\t\t\tif (audvol_cal_info &&\n"
                "\t\t\t    (audvol_cal_info->path == path) &&\n"
                "\t\t\t    (audvol_cal_info->app_type == app_type) &&\n"
                "\t\t\t    (cal_block->cal_data.size > 0))\n"
                "\t\t\t\treturn cal_block;\n",
            ),
            (
                "\t\t\taudproc_cal_info = cal_block->cal_info;\n"
                "\t\t\tif ((audproc_cal_info->path == path) &&\n"
                "\t\t\t    (audproc_cal_info->app_type == app_type) &&\n"
                "\t\t\t    (audproc_cal_info->acdb_id == acdb_id) &&\n"
                "\t\t\t    (audproc_cal_info->sample_rate == sample_rate) &&\n"
                "\t\t\t    (cal_block->cal_data.size > 0))\n"
                "\t\t\t\treturn cal_block;\n"
                "\t\t} else if (cal_index == ADM_AUDVOL_CAL) {\n"
                "\t\t\taudvol_cal_info = cal_block->cal_info;\n"
                "\t\t\tif ((audvol_cal_info->path == path) &&\n"
                "\t\t\t    (audvol_cal_info->app_type == app_type) &&\n"
                "\t\t\t    (audvol_cal_info->acdb_id == acdb_id) &&\n"
                "\t\t\t    (cal_block->cal_data.size > 0))\n"
                "\t\t\t\treturn cal_block;\n",
                "\t\t\taudproc_cal_info = cal_block->cal_info;\n"
                "\t\t\tif (audproc_cal_info &&\n"
                "\t\t\t    (audproc_cal_info->path == path) &&\n"
                "\t\t\t    (audproc_cal_info->app_type == app_type) &&\n"
                "\t\t\t    (audproc_cal_info->acdb_id == acdb_id) &&\n"
                "\t\t\t    (audproc_cal_info->sample_rate == sample_rate) &&\n"
                "\t\t\t    (cal_block->cal_data.size > 0))\n"
                "\t\t\t\treturn cal_block;\n"
                "\t\t} else if (cal_index == ADM_AUDVOL_CAL) {\n"
                "\t\t\taudvol_cal_info = cal_block->cal_info;\n"
                "\t\t\tif (audvol_cal_info &&\n"
                "\t\t\t    (audvol_cal_info->path == path) &&\n"
                "\t\t\t    (audvol_cal_info->app_type == app_type) &&\n"
                "\t\t\t    (audvol_cal_info->acdb_id == acdb_id) &&\n"
                "\t\t\t    (cal_block->cal_data.size > 0))\n"
                "\t\t\t\treturn cal_block;\n",
            ),
            (
                "\t\t\taudproc_cal_info = cal_block->cal_info;\n"
                "\t\t\tif ((cal_block->buffer_number == buffer_idx_w_path) &&\n"
                "\t\t\t    (audproc_cal_info->path == path) &&\n"
                "\t\t\t    (audproc_cal_info->app_type == app_type) &&\n"
                "\t\t\t    (audproc_cal_info->acdb_id == acdb_id) &&\n"
                "\t\t\t    (audproc_cal_info->sample_rate == sample_rate) &&\n"
                "\t\t\t    (cal_block->cal_data.size > 0))\n"
                "\t\t\t\treturn cal_block;\n"
                "\t\t} else if (cal_index == ADM_AUDVOL_CAL) {\n"
                "\t\t\taudvol_cal_info = cal_block->cal_info;\n"
                "\t\t\tif ((cal_block->buffer_number == buffer_idx_w_path) &&\n"
                "\t\t\t    (audvol_cal_info->path == path) &&\n"
                "\t\t\t    (audvol_cal_info->app_type == app_type) &&\n"
                "\t\t\t    (audvol_cal_info->acdb_id == acdb_id) &&\n"
                "\t\t\t    (cal_block->cal_data.size > 0))\n"
                "\t\t\t\treturn cal_block;\n",
                "\t\t\taudproc_cal_info = cal_block->cal_info;\n"
                "\t\t\tif (audproc_cal_info &&\n"
                "\t\t\t    (cal_block->buffer_number == buffer_idx_w_path) &&\n"
                "\t\t\t    (audproc_cal_info->path == path) &&\n"
                "\t\t\t    (audproc_cal_info->app_type == app_type) &&\n"
                "\t\t\t    (audproc_cal_info->acdb_id == acdb_id) &&\n"
                "\t\t\t    (audproc_cal_info->sample_rate == sample_rate) &&\n"
                "\t\t\t    (cal_block->cal_data.size > 0))\n"
                "\t\t\t\treturn cal_block;\n"
                "\t\t} else if (cal_index == ADM_AUDVOL_CAL) {\n"
                "\t\t\taudvol_cal_info = cal_block->cal_info;\n"
                "\t\t\tif (audvol_cal_info &&\n"
                "\t\t\t    (cal_block->buffer_number == buffer_idx_w_path) &&\n"
                "\t\t\t    (audvol_cal_info->path == path) &&\n"
                "\t\t\t    (audvol_cal_info->app_type == app_type) &&\n"
                "\t\t\t    (audvol_cal_info->acdb_id == acdb_id) &&\n"
                "\t\t\t    (cal_block->cal_data.size > 0))\n"
                "\t\t\t\treturn cal_block;\n",
            ),
            (
                "\tif (port_idx < 0) {\n"
                "\t\tpr_err(\"%s: Invalid port_id 0x%x\\n\", __func__, port_id);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tpr_debug(\"%s: port_id %#x copp_idx %d fe_id %d enable %d\\n\",\n",
                "\tif (port_idx < 0 || copp_idx < 0 || copp_idx >= MAX_COPPS_PER_PORT ||\n"
                "\t    fe_id < 0 || fe_id >= MAX_FE_ID) {\n"
                "\t\tpr_err(\"%s: Invalid port_id 0x%x copp_idx %d fe_id %d\\n\",\n"
                "\t\t       __func__, port_id, copp_idx, fe_id);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tpr_debug(\"%s: port_id %#x copp_idx %d fe_id %d enable %d\\n\",\n",
            ),
            (
                "\tif (out_channels <= 0 || out_channels > AUDPROC_MFC_OUT_CHANNELS_MAX) {\n"
                "\t\tpr_err(\"%s: unsupported out channels=%d\\n\",\n"
                "\t\t\t __func__, out_channels);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (out_channels <= 0 || out_channels > AUDPROC_MFC_OUT_CHANNELS_MAX ||\n"
                "\t    in_channels <= 0 || in_channels > ADM_MAX_CHANNELS) {\n"
                "\t\tpr_err(\"%s: unsupported in/out channels=%d/%d\\n\",\n"
                "\t\t\t __func__, in_channels, out_channels);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tstruct msm_pcm_channel_mixer *cfg = NULL;\n"
                "\tint rc =0, i, j;\n"
                "\n"
                "\tcfg =kzalloc(sizeof(struct msm_pcm_channel_mixer),\n",
                "\tstruct msm_pcm_channel_mixer *cfg = NULL;\n"
                "\tint rc =0, i, j;\n"
                "\n"
                "\tif (out_channels <= 0 || out_channels > ADM_MAX_CHANNELS ||\n"
                "\t    in_channels <= 0 || in_channels > ADM_MAX_CHANNELS)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tcfg =kzalloc(sizeof(struct msm_pcm_channel_mixer),\n",
            ),
            (
                "\t\t\tif ((ec_ref_ch != 0)\n"
                "\t\t\t\t&& (path != ADM_PATH_PLAYBACK)\n"
                "\t\t\t\t&& (open_v8.endpoint_id_2 != 0xFFFF)) {\n"
                "\t\t\t\tep2_payload.dev_num_channel =\n"
                "\t\t\t\t\tec_ref_ch;\n",
                "\t\t\tif ((ec_ref_ch != 0)\n"
                "\t\t\t\t&& (path != ADM_PATH_PLAYBACK)\n"
                "\t\t\t\t&& (open_v8.endpoint_id_2 != 0xFFFF)) {\n"
                "\t\t\t\tif (ec_ref_ch < 0 ||\n"
                "\t\t\t\t    ec_ref_ch > PCM_FORMAT_MAX_NUM_CHANNEL_V8)\n"
                "\t\t\t\t\treturn -EINVAL;\n"
                "\t\t\t\tep2_payload.dev_num_channel =\n"
                "\t\t\t\t\tec_ref_ch;\n",
            ),
            (
                "\t\t\tret = adm_apr_send_pkt((uint32_t *) adm_params,\n"
                "\t\t\t\t&this_adm.copp.wait[port_idx][copp_idx],\n"
                "\t\t\t\tport_idx, copp_idx, open_v8.hdr.opcode);\n"
                "\t\t\tif (ret < 0) {\n"
                "\t\t\t\tpr_err(\"%s: port_id: 0x%x for[0x%x] failed %d for open_v8\\n\",\n"
                "\t\t\t\t\t__func__, tmp_port, port_id, ret);\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t\tkfree(adm_params);\n",
                "\t\t\tret = adm_apr_send_pkt((uint32_t *) adm_params,\n"
                "\t\t\t\t&this_adm.copp.wait[port_idx][copp_idx],\n"
                "\t\t\t\tport_idx, copp_idx, open_v8.hdr.opcode);\n"
                "\t\t\tkfree(adm_params);\n"
                "\t\t\tif (ret < 0) {\n"
                "\t\t\t\tpr_err(\"%s: port_id: 0x%x for[0x%x] failed %d for open_v8\\n\",\n"
                "\t\t\t\t\t__func__, tmp_port, port_id, ret);\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n",
            ),
            (
                "\t/* Assumes port_ids have already been validated during adm_open */\n"
                "\tcmd_size = (sizeof(struct adm_cmd_matrix_map_routings_v5) +\n",
                "\tif (!payload_map.num_copps ||\n"
                "\t    payload_map.num_copps > MAX_COPPS_PER_PORT)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* Assumes port_ids have already been validated during adm_open */\n"
                "\tcmd_size = (sizeof(struct adm_cmd_matrix_map_routings_v5) +\n",
            ),
            (
                "\t\tcopp_idx = payload_map.copp_idx[i];\n"
                "\t\tcopps_list[i] = atomic_read(&this_adm.copp.id[port_idx]\n"
                "\t\t\t\t\t\t\t     [copp_idx]);\n",
                "\t\tcopp_idx = payload_map.copp_idx[i];\n"
                "\t\tif (copp_idx < 0 || copp_idx >= MAX_COPPS_PER_PORT) {\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto fail_cmd;\n"
                "\t\t}\n"
                "\t\tcopps_list[i] = atomic_read(&this_adm.copp.id[port_idx]\n"
                "\t\t\t\t\t\t\t     [copp_idx]);\n",
            ),
            (
                "\tatomic_dec(&this_adm.copp.cnt[port_idx][copp_idx]);\n"
                "\tif (!(atomic_read(&this_adm.copp.cnt[port_idx][copp_idx]))) {\n",
                "\tif (atomic_dec_if_positive(&this_adm.copp.cnt[port_idx][copp_idx]) == 0) {\n",
            ),
            (
                "\t\t\tif (ret < 0) {\n"
                "\t\t\t\tpr_err(\"%s: adm mem unmmap err %d\",\n"
                "\t\t\t\t\t__func__, ret);\n"
                "\t\t\t}\n"
                "\t\t\tmsm_audio_ion_free(\n"
                "\t\t\t\tthis_adm.sourceTrackingData.dma_buf);\n",
                "\t\t\tif (ret < 0) {\n"
                "\t\t\t\tpr_err(\"%s: adm mem unmmap err %d\",\n"
                "\t\t\t\t\t__func__, ret);\n"
                "\t\t\t}\n"
                "\t\t\tif (this_adm.sourceTrackingData.dma_buf)\n"
                "\t\t\t\tmsm_audio_ion_free(\n"
                "\t\t\t\t\tthis_adm.sourceTrackingData.dma_buf);\n",
            ),
            (
                "\t\t\tif (this_adm.tx_port_id == port_id) {\n"
                "\t\t\t\tmutex_lock(&this_adm.cal_data[cal_index]->lock);\n"
                "\t\t\t\tcal_block = cal_utils_get_only_cal_block(\n"
                "\t\t\t\t\t\tthis_adm.cal_data[cal_index]);\n"
                "\t\t\t\tif (cal_block != NULL) {\n"
                "\t\t\t\t\tresult = true;\n"
                "\t\t\t\t\tpr_debug(\"%s: cma_alloc %d\\n\",\n"
                "\t\t\t\t\t\t __func__, cal_block->cma_mem);\n"
                "\t\t\t\t}\n"
                "\t\t\t\tif (result && app_type == 0) {\n"
                "\t\t\t\t\taudproc_cal_info = cal_block->cal_info;\n"
                "\t\t\t\t\tapp_type = audproc_cal_info->app_type;\n"
                "\t\t\t\t}\n",
                "\t\t\tif (this_adm.tx_port_id == port_id &&\n"
                "\t\t\t    this_adm.cal_data[cal_index]) {\n"
                "\t\t\t\tmutex_lock(&this_adm.cal_data[cal_index]->lock);\n"
                "\t\t\t\tcal_block = cal_utils_get_only_cal_block(\n"
                "\t\t\t\t\t\tthis_adm.cal_data[cal_index]);\n"
                "\t\t\t\tif (cal_block != NULL) {\n"
                "\t\t\t\t\tresult = true;\n"
                "\t\t\t\t\tpr_debug(\"%s: cma_alloc %d\\n\",\n"
                "\t\t\t\t\t\t __func__, cal_block->cma_mem);\n"
                "\t\t\t\t}\n"
                "\t\t\t\tif (result && app_type == 0) {\n"
                "\t\t\t\t\taudproc_cal_info = cal_block->cal_info;\n"
                "\t\t\t\t\tif (audproc_cal_info)\n"
                "\t\t\t\t\t\tapp_type = audproc_cal_info->app_type;\n"
                "\t\t\t\t}\n",
            ),
            (
                "\tif (this_adm.tx_port_id == port_id) {\n"
                "\t\tmutex_lock(&this_adm.cal_data[cal_index]->lock);\n"
                "\t\tcal_block = cal_utils_get_only_cal_block(\n"
                "\t\t\t\tthis_adm.cal_data[cal_index]);\n"
                "\t\tif (cal_block != NULL) {\n"
                "\t\t\tresult = true;\n"
                "\t\t\tpr_debug(\"%s: cma_alloc %d\\n\",\n"
                "\t\t\t\t __func__, cal_block->cma_mem);\n"
                "\t\t}\n"
                "\t\tif (result && app_type == 0) {\n"
                "\t\t\taudproc_cal_info = cal_block->cal_info;\n"
                "\t\t\tapp_type = audproc_cal_info->app_type;\n"
                "\t\t}\n",
                "\tif (this_adm.tx_port_id == port_id &&\n"
                "\t    this_adm.cal_data[cal_index]) {\n"
                "\t\tmutex_lock(&this_adm.cal_data[cal_index]->lock);\n"
                "\t\tcal_block = cal_utils_get_only_cal_block(\n"
                "\t\t\t\tthis_adm.cal_data[cal_index]);\n"
                "\t\tif (cal_block != NULL) {\n"
                "\t\t\tresult = true;\n"
                "\t\t\tpr_debug(\"%s: cma_alloc %d\\n\",\n"
                "\t\t\t\t __func__, cal_block->cma_mem);\n"
                "\t\t}\n"
                "\t\tif (result && app_type == 0) {\n"
                "\t\t\taudproc_cal_info = cal_block->cal_info;\n"
                "\t\t\tif (audproc_cal_info)\n"
                "\t\t\t\tapp_type = audproc_cal_info->app_type;\n"
                "\t\t}\n",
            ),
            (
                "\tmutex_lock(&this_adm.cal_data[ADM_RTAC_AUDVOL_CAL]->lock);\n"
                "\n"
                "\tcal_block = cal_utils_get_only_cal_block(\n"
                "\t\tthis_adm.cal_data[ADM_RTAC_AUDVOL_CAL]);\n",
                "\tif (!this_adm.cal_data[ADM_RTAC_AUDVOL_CAL])\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&this_adm.cal_data[ADM_RTAC_AUDVOL_CAL]->lock);\n"
                "\n"
                "\tcal_block = cal_utils_get_only_cal_block(\n"
                "\t\tthis_adm.cal_data[ADM_RTAC_AUDVOL_CAL]);\n",
            ),
            (
                "\tget_rtac_adm_data(&rtac_adm_data);\n"
                "\tfor (; i < rtac_adm_data.num_of_dev; i++) {\n",
                "\tget_rtac_adm_data(&rtac_adm_data);\n"
                "\tfor (; i < rtac_adm_data.num_of_dev &&\n"
                "\t       i < ARRAY_SIZE(rtac_adm_data.device); i++) {\n",
            ),
            (
                "\tcal_index = get_cal_type_index(cal_type);\n"
                "\tif (cal_index < 0) {\n"
                "\t\tpr_err(\"%s: could not get cal index %d!\\n\",\n"
                "\t\t\t__func__, cal_index);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto done;\n"
                "\t}\n"
                "\n"
                "\tatomic_set(&this_adm.mem_map_index, cal_index);\n",
                "\tcal_index = get_cal_type_index(cal_type);\n"
                "\tif (cal_index < 0 || cal_block == NULL) {\n"
                "\t\tpr_err(\"%s: could not get cal index %d or cal_block NULL!\\n\",\n"
                "\t\t\t__func__, cal_index);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto done;\n"
                "\t}\n"
                "\n"
                "\tatomic_set(&this_adm.mem_map_index, cal_index);\n",
            ),
            (
                "\tint rc  = 0;\n"
                "\n"
                "\tpr_debug(\"%s: period %d step %d curve %d\\n\", __func__,\n",
                "\tint rc  = 0;\n"
                "\n"
                "\tif (!softvol_param)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_debug(\"%s: period %d step %d curve %d\\n\", __func__,\n",
            ),
            (
                "\t/* Maps audio_dev_ctrl path definition to ACDB definition */\n"
                "\tif (get_cal_path(path) != RX_DEVICE) {\n"
                "\t\tpr_err(\"%s: acdb_path %d\\n\", __func__, path);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\trc = adm_set_pp_params(port_id, copp_idx, NULL, (u8 *) params, size);\n",
                "\tif (!params || size <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* Maps audio_dev_ctrl path definition to ACDB definition */\n"
                "\tif (get_cal_path(path) != RX_DEVICE) {\n"
                "\t\tpr_err(\"%s: acdb_path %d\\n\", __func__, path);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\trc = adm_set_pp_params(port_id, copp_idx, NULL, (u8 *) params, size);\n",
            ),
            (
                "\tif (this_adm.cal_data[cal_index] == NULL) {\n"
                "\t\tpr_debug(\"%s: cal_index %d not allocated!\\n\",\n"
                "\t\t\t__func__, cal_index);\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tif (get_cal_path(path) != RX_DEVICE) {\n",
                "\tif (cal_index < 0 || cal_index >= ADM_MAX_CAL_TYPES ||\n"
                "\t    !params || !size)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (this_adm.cal_data[cal_index] == NULL) {\n"
                "\t\tpr_debug(\"%s: cal_index %d not allocated!\\n\",\n"
                "\t\t\t__func__, cal_index);\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tif (get_cal_path(path) != RX_DEVICE) {\n",
            ),
            (
                "\tmemcpy(params, cal_block->cal_data.kvaddr, cal_block->cal_data.size);\n"
                "\t*size = cal_block->cal_data.size;\n",
                "\tif (!cal_block->cal_data.kvaddr ||\n"
                "\t    cal_block->cal_data.size > cal_block->map_data.map_size) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto unlock;\n"
                "\t}\n"
                "\tmemcpy(params, cal_block->cal_data.kvaddr, cal_block->cal_data.size);\n"
                "\t*size = cal_block->cal_data.size;\n",
            ),
            (
                "\tpr_debug(\"%s: Enter, port_id %d, copp_idx %d\\n\",\n"
                "\t\t  __func__, port_id, copp_idx);\n"
                "\n"
                "\tmax_param_size = sizeof(struct adm_param_fluence_soundfocus_t) +\n",
                "\tpr_debug(\"%s: Enter, port_id %d, copp_idx %d\\n\",\n"
                "\t\t  __func__, port_id, copp_idx);\n"
                "\tif (!soundFocusData)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmax_param_size = sizeof(struct adm_param_fluence_soundfocus_t) +\n",
            ),
            (
                "\tpr_debug(\"%s: Enter, port_id %d, copp_idx %d\\n\",\n"
                "\t\t  __func__, port_id, copp_idx);\n"
                "\n"
                "\tif (!this_adm.sourceTrackingData.memmap.paddr) {\n",
                "\tpr_debug(\"%s: Enter, port_id %d, copp_idx %d\\n\",\n"
                "\t\t  __func__, port_id, copp_idx);\n"
                "\tif (!sourceTrackingData)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!this_adm.sourceTrackingData.memmap.paddr) {\n",
            ),
            (
                "\t/* How do we know what the param data was retrieved with for hdr size */\n"
                "\tsource_tracking_params =\n"
                "\t\t(struct adm_param_fluence_sourcetracking_t\n"
                "\t\t\t *) (this_adm.sourceTrackingData.memmap.kvaddr +\n"
                "\t\t\t     sizeof(struct param_hdr_v3));\n",
                "\tif (!this_adm.sourceTrackingData.memmap.kvaddr ||\n"
                "\t    this_adm.sourceTrackingData.memmap.size <\n"
                "\t    sizeof(struct param_hdr_v3) +\n"
                "\t    sizeof(struct adm_param_fluence_sourcetracking_t)) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto done;\n"
                "\t}\n"
                "\t/* How do we know what the param data was retrieved with for hdr size */\n"
                "\tsource_tracking_params =\n"
                "\t\t(struct adm_param_fluence_sourcetracking_t\n"
                "\t\t\t *) (this_adm.sourceTrackingData.memmap.kvaddr +\n"
                "\t\t\t     sizeof(struct param_hdr_v3));\n",
            ),
            (
                "void adm_exit(void)\n"
                "{\n"
                "\tmutex_destroy(&this_adm.adm_apr_lock);\n"
                "\tif (this_adm.apr)\n"
                "\t\tadm_reset_data();\n"
                "\tadm_delete_cal_data();\n"
                "}\n",
                "void adm_exit(void)\n"
                "{\n"
                "\tif (this_adm.apr)\n"
                "\t\tadm_reset_data();\n"
                "\tadm_delete_cal_data();\n"
                "\tmutex_destroy(&this_adm.adm_apr_lock);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 18. techpack/audio/dsp/q6common.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/q6common.c",
        "/* COS17_R9_W3A_Q6COMMON_FIX */",
        "q6common.c guard u32 packed_size overflow in q6common_pack_pp_params and _v2",
        [
            (
                "\tif (param_data != NULL) {\n"
                "\t\tmemcpy(dest + packed_size, param_data, param_size);\n"
                "\t\tpacked_size += param_size;\n"
                "\t}\n"
                "\n"
                "\t*total_size = packed_size;\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "EXPORT_SYMBOL(q6common_pack_pp_params);\n",
                "\tif (param_data != NULL) { /* COS17_R9_W3A_Q6COMMON_FIX */\n"
                "\t\tif (param_size > U32_MAX - packed_size)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tmemcpy(dest + packed_size, param_data, param_size);\n"
                "\t\tpacked_size += param_size;\n"
                "\t}\n"
                "\n"
                "\t*total_size = packed_size;\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "EXPORT_SYMBOL(q6common_pack_pp_params);\n",
            ),
            (
                "\tif (param_data != NULL) {\n"
                "\t\tmemcpy(dest + packed_size, param_data, param_size);\n"
                "\t\tpacked_size += param_size;\n"
                "\t}\n"
                "\n"
                "\t*total_size = packed_size;\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "EXPORT_SYMBOL(q6common_pack_pp_params_v2);\n",
                "\tif (param_data != NULL) {\n"
                "\t\tif (param_size > U32_MAX - packed_size)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tmemcpy(dest + packed_size, param_data, param_size);\n"
                "\t\tpacked_size += param_size;\n"
                "\t}\n"
                "\n"
                "\t*total_size = packed_size;\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "EXPORT_SYMBOL(q6common_pack_pp_params_v2);\n",
            ),
        ],
    )

    # =========================================================================
    # 19. techpack/audio/dsp/q6lsm.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/q6lsm.c",
        "/* COS17_R9_W3A_Q6LSM_FIX */",
        "q6lsm.c fix callback OOB/overflow, apr_users UAF, set_params_v3/media_fmt overflows, open_v3 leak, -EBUSY/cal_alloc UAF, and lab_buffer NULL",
        [
            (
                "\t\tcal_utils_clear_cal_block_q6maps(LSM_MAX_CAL_IDX,\n"
                "\t\t\tlsm_common.cal_data);\n"
                "\t\tmutex_lock(&lsm_common.cal_data[LSM_CUSTOM_TOP_IDX]->lock);\n"
                "\t\tlsm_common.set_custom_topology = 1;\n"
                "\t\tmutex_unlock(&lsm_common.cal_data[LSM_CUSTOM_TOP_IDX]->lock);\n",
                "\t\tcal_utils_clear_cal_block_q6maps(LSM_MAX_CAL_IDX,\n"
                "\t\t\tlsm_common.cal_data);\n"
                "\t\tif (lsm_common.cal_data[LSM_CUSTOM_TOP_IDX]) { /* COS17_R9_W3A_Q6LSM_FIX */\n"
                "\t\t\tmutex_lock(&lsm_common.cal_data[LSM_CUSTOM_TOP_IDX]->lock);\n"
                "\t\t\tlsm_common.set_custom_topology = 1;\n"
                "\t\t\tmutex_unlock(&lsm_common.cal_data[LSM_CUSTOM_TOP_IDX]->lock);\n"
                "\t\t}\n",
            ),
            (
                "\tif (cal_index == LSM_CUSTOM_TOP_IDX) {\n"
                "\t\tmutex_lock(&lsm_common.cal_data[LSM_CUSTOM_TOP_IDX]->lock);\n"
                "\t\tlsm_common.set_custom_topology = 1;\n"
                "\t\tmutex_unlock(&lsm_common.cal_data[LSM_CUSTOM_TOP_IDX]->lock);\n"
                "\t}\n",
                "\tif (cal_index == LSM_CUSTOM_TOP_IDX &&\n"
                "\t    lsm_common.cal_data[LSM_CUSTOM_TOP_IDX]) {\n"
                "\t\tmutex_lock(&lsm_common.cal_data[LSM_CUSTOM_TOP_IDX]->lock);\n"
                "\t\tlsm_common.set_custom_topology = 1;\n"
                "\t\tmutex_unlock(&lsm_common.cal_data[LSM_CUSTOM_TOP_IDX]->lock);\n"
                "\t}\n",
            ),
            (
                "\tpayload = data->payload;\n"
                "\tpr_debug(\"%s: Session %d opcode 0x%x token 0x%x payload size %d\\n\"\n"
                "\t\t\t \"payload [0] = 0x%x\\n\", __func__, client->session,\n"
                "\t\tdata->opcode, data->token, data->payload_size, payload[0]);\n"
                "\tif (data->opcode == LSM_DATA_EVENT_READ_DONE) {\n"
                "\t\tstruct lsm_cmd_read_done read_done;\n"
                "\n"
                "\t\ttoken = data->token;\n"
                "\t\tif (data->payload_size > sizeof(read_done) ||\n"
                "\t\t\t\tdata->payload_size < 6 * sizeof(payload[0])) {\n"
                "\t\t\tpr_err(\"%s: read done error payload size %d expected size %zd\\n\",\n"
                "\t\t\t\t__func__, data->payload_size,\n"
                "\t\t\t\tsizeof(read_done));\n"
                "\t\t\tspin_unlock_irqrestore(&lsm_session_lock, flags);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tpr_debug(\"%s: opcode %x status %x lsw %x msw %x mem_map handle %x\\n\",\n"
                "\t\t\t__func__, data->opcode, payload[0], payload[1],\n"
                "\t\t\tpayload[2], payload[3]);\n"
                "\t\tread_done.status = payload[0];\n",
                "\tpayload = data->payload;\n"
                "\tpr_debug(\"%s: Session %d opcode 0x%x token 0x%x payload size %d\\n\"\n"
                "\t\t\t \"payload [0] = 0x%x\\n\", __func__, client->session,\n"
                "\t\tdata->opcode, data->token, data->payload_size,\n"
                "\t\t(payload && data->payload_size >= sizeof(uint32_t)) ? payload[0] : 0);\n"
                "\tif (data->opcode == LSM_DATA_EVENT_READ_DONE) {\n"
                "\t\tstruct lsm_cmd_read_done read_done;\n"
                "\n"
                "\t\ttoken = data->token;\n"
                "\t\tif (!payload || data->payload_size > sizeof(read_done) ||\n"
                "\t\t\t\tdata->payload_size < 6 * sizeof(payload[0])) {\n"
                "\t\t\tpr_err(\"%s: read done error payload size %d expected size %zd\\n\",\n"
                "\t\t\t\t__func__, data->payload_size,\n"
                "\t\t\t\tsizeof(read_done));\n"
                "\t\t\tspin_unlock_irqrestore(&lsm_session_lock, flags);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tmemset(&read_done, 0, sizeof(read_done));\n"
                "\t\tpr_debug(\"%s: opcode %x status %x lsw %x msw %x mem_map handle %x\\n\",\n"
                "\t\t\t__func__, data->opcode, payload[0], payload[1],\n"
                "\t\t\tpayload[2], payload[3]);\n"
                "\t\tread_done.status = payload[0];\n",
            ),
            (
                "\t\tuint32_t payload_min_size_expected = 0;\n"
                "\t\tuint32_t param_size = 0, ret = 0;\n"
                "\t\t/*\n"
                "\t\t * sizeof(uint32_t) is added to accomodate the status field\n"
                "\t\t * in adsp response payload\n"
                "\t\t */\n"
                "\n"
                "\t\tif (data->opcode == LSM_SESSION_CMDRSP_GET_PARAMS_V3)\n"
                "\t\t\tpayload_min_size_expected  =  sizeof(uint32_t) +\n"
                "\t\t\t\t\t\tsizeof(struct param_hdr_v3);\n"
                "\t\telse\n"
                "\t\t\tpayload_min_size_expected  =  sizeof(uint32_t) +\n"
                "\t\t\t\t\t\tsizeof(struct param_hdr_v2);\n"
                "\n"
                "\t\tif (data->payload_size < payload_min_size_expected) {\n"
                "\t\t\tpr_err(\"%s: invalid payload size %d expected size %d\\n\",\n"
                "\t\t\t\t__func__, data->payload_size,\n"
                "\t\t\t\tpayload_min_size_expected);\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto done;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (data->opcode == LSM_SESSION_CMDRSP_GET_PARAMS_V3)\n"
                "\t\t\tparam_size = payload[4];\n"
                "\t\telse\n"
                "\t\t\tparam_size = payload[3];\n"
                "\n"
                "\t\tif (data->payload_size != payload_min_size_expected + param_size) {\n",
                "\t\tuint32_t payload_min_size_expected = 0;\n"
                "\t\tuint32_t param_size = 0;\n"
                "\t\tint ret = 0;\n"
                "\t\t/*\n"
                "\t\t * sizeof(uint32_t) is added to accomodate the status field\n"
                "\t\t * in adsp response payload\n"
                "\t\t */\n"
                "\n"
                "\t\tif (data->opcode == LSM_SESSION_CMDRSP_GET_PARAMS_V3)\n"
                "\t\t\tpayload_min_size_expected  =  sizeof(uint32_t) +\n"
                "\t\t\t\t\t\tsizeof(struct param_hdr_v3);\n"
                "\t\telse\n"
                "\t\t\tpayload_min_size_expected  =  sizeof(uint32_t) +\n"
                "\t\t\t\t\t\tsizeof(struct param_hdr_v2);\n"
                "\n"
                "\t\tif (!payload || data->payload_size < payload_min_size_expected) {\n"
                "\t\t\tpr_err(\"%s: invalid payload size %d expected size %d\\n\",\n"
                "\t\t\t\t__func__, data->payload_size,\n"
                "\t\t\t\tpayload_min_size_expected);\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto done;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (data->opcode == LSM_SESSION_CMDRSP_GET_PARAMS_V3)\n"
                "\t\t\tparam_size = payload[4];\n"
                "\t\telse\n"
                "\t\t\tparam_size = payload[3];\n"
                "\n"
                "\t\tif (param_size > data->payload_size - payload_min_size_expected ||\n"
                "\t\t    data->payload_size != payload_min_size_expected + param_size) {\n",
            ),
            (
                "\t} else if (data->opcode == APR_BASIC_RSP_RESULT) {\n"
                "\t\ttoken = data->token;\n"
                "\t\tswitch (payload[0]) {\n",
                "\t} else if (data->opcode == APR_BASIC_RSP_RESULT) {\n"
                "\t\ttoken = data->token;\n"
                "\t\tif (!payload || data->payload_size < 2 * sizeof(payload[0])) {\n"
                "\t\t\tpr_err(\"%s: basic rsp invalid payload size[%d]\\n\",\n"
                "\t\t\t\t__func__, data->payload_size);\n"
                "\t\t\tspin_unlock_irqrestore(&lsm_session_lock, flags);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tswitch (payload[0]) {\n",
            ),
            (
                "static int q6lsm_mmap_apr_dereg(void)\n"
                "{\n"
                "\tif (lsm_common.apr) {\n"
                "\t\tif (atomic_read(&lsm_common.apr_users) <= 0) {\n"
                "\t\t\tWARN(\"%s: APR common port already closed\\n\", __func__);\n"
                "\t\t} else {\n"
                "\t\t\tif (atomic_dec_return(&lsm_common.apr_users) == 0) {\n"
                "\t\t\t\tapr_deregister(lsm_common.apr);\n"
                "\t\t\t\tpr_debug(\"%s: APR De-Register common port\\n\",\n"
                "\t\t\t\t\t__func__);\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\treturn 0;\n"
                "}\n",
                "static int q6lsm_mmap_apr_dereg(void)\n"
                "{\n"
                "\tif (lsm_common.apr) {\n"
                "\t\tint users = atomic_dec_if_positive(&lsm_common.apr_users);\n"
                "\n"
                "\t\tif (users < 0) {\n"
                "\t\t\tWARN(1, \"%s: APR common port already closed\\n\", __func__);\n"
                "\t\t} else if (users == 0) {\n"
                "\t\t\tapr_deregister(lsm_common.apr);\n"
                "\t\t\tlsm_common.apr = NULL;\n"
                "\t\t\tpr_debug(\"%s: APR De-Register common port\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t}\n"
                "\t}\n"
                "\treturn 0;\n"
                "}\n",
            ),
            (
                "\tapr_deregister(client->apr);\n"
                "\tq6lsm_mmap_apr_dereg();\n"
                "\tclient->mmap_apr = NULL;\n",
                "\tif (client->apr)\n"
                "\t\tapr_deregister(client->apr);\n"
                "\tif (client->mmap_apr) {\n"
                "\t\tq6lsm_mmap_apr_dereg();\n"
                "\t\tclient->mmap_apr = NULL;\n"
                "\t}\n",
            ),
            (
                "\tif (wait)\n"
                "\t\tmutex_unlock(&lsm_common.apr_lock);\n"
                "\n"
                "\tif (mmap_p && *mmap_p == 0)\n"
                "\t\tret = -ENOMEM;\n"
                "\tmmap_handle_p = NULL;\n",
                "\tif (mmap_p) {\n"
                "\t\tspin_lock_irqsave(&mmap_lock, flags);\n"
                "\t\tmmap_handle_p = NULL;\n"
                "\t\tspin_unlock_irqrestore(&mmap_lock, flags);\n"
                "\t}\n"
                "\tif (wait)\n"
                "\t\tmutex_unlock(&lsm_common.apr_lock);\n"
                "\n"
                "\tif (mmap_p && *mmap_p == 0)\n"
                "\t\tret = -ENOMEM;\n",
            ),
            (
                "\tif (param_data != NULL) {\n"
                "\t\tif (provided_size < hdr_size + param_size) {\n"
                "\t\t\tpr_err(\"%s: Provided size %zu is not large enough, need %zu\\n\",\n"
                "\t\t\t       __func__, provided_size, hdr_size + param_size);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n",
                "\tif (param_data != NULL) {\n"
                "\t\tif (param_size > provided_size - hdr_size) {\n"
                "\t\t\tpr_err(\"%s: Provided size %zu is not large enough, need %zu\\n\",\n"
                "\t\t\t       __func__, provided_size, hdr_size + param_size);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n",
            ),
            (
                "\tpkt_size = sizeof(struct lsm_session_cmd_set_params_v2);\n"
                "\t/* Only include param size in packet size when inband */\n"
                "\tif (param_data != NULL)\n"
                "\t\tpkt_size += param_size;\n",
                "\tpkt_size = sizeof(struct lsm_session_cmd_set_params_v2);\n"
                "\t/* Only include param size in packet size when inband */\n"
                "\tif (param_data != NULL) {\n"
                "\t\tif (param_size > U16_MAX - pkt_size)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tpkt_size += param_size;\n"
                "\t}\n",
            ),
            (
                "\tpkt_size = sizeof(struct lsm_session_cmd_set_params_v3);\n"
                "\t/* Only include param size in packet size when inband */\n"
                "\tif (param_data != NULL)\n"
                "\t\tpkt_size += param_size;\n",
                "\tpkt_size = sizeof(struct lsm_session_cmd_set_params_v3);\n"
                "\t/* Only include param size in packet size when inband */\n"
                "\tif (param_data != NULL) {\n"
                "\t\tif (param_size > U16_MAX - pkt_size)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tpkt_size += param_size;\n"
                "\t}\n",
            ),
            (
                "\ttotal_size = sizeof(union param_hdrs) + param_info->param_size;\n"
                "\tpacked_data = kzalloc(total_size, GFP_KERNEL);\n",
                "\tif (param_info->param_size > U16_MAX - sizeof(union param_hdrs))\n"
                "\t\treturn -EINVAL;\n"
                "\ttotal_size = sizeof(union param_hdrs) + param_info->param_size;\n"
                "\tpacked_data = kzalloc(total_size, GFP_KERNEL);\n",
            ),
            (
                "\tcmd_size = sizeof(struct lsm_stream_cmd_open_tx_v3);\n"
                "\tcmd_size += client->num_stages * sizeof(struct lsm_stream_stage_info);\n"
                "\topen_v3 = kzalloc(cmd_size, GFP_KERNEL);\n"
                "\tif (!open_v3)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tq6lsm_add_hdr(client, &open_v3->hdr, cmd_size, true);\n"
                "\topen_v3->hdr.opcode = LSM_SESSION_CMD_OPEN_TX_V3;\n"
                "\topen_v3->num_stages = client->num_stages;\n"
                "\tuint32_ptr = &open_v3->num_stages;\n"
                "\tuint32_ptr++;\n"
                "\n"
                "\tfor (; stage_idx < client->num_stages; stage_idx++) {\n"
                "\t\tapp_type = client->stage_cfg[stage_idx].app_type;\n"
                "\t\trc = q6lsm_get_topology_for_app_type(client, app_type, &topology_id);\n"
                "\t\tif (rc) {\n"
                "\t\t\tpr_err(\"%s: failed to get topology for stage %d\\n\",\n"
                "\t\t\t\t __func__, stage_idx);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n",
                "\tif (!client->num_stages ||\n"
                "\t    client->num_stages > ARRAY_SIZE(client->stage_cfg))\n"
                "\t\treturn -EINVAL;\n"
                "\tcmd_size = sizeof(struct lsm_stream_cmd_open_tx_v3);\n"
                "\tcmd_size += client->num_stages * sizeof(struct lsm_stream_stage_info);\n"
                "\topen_v3 = kzalloc(cmd_size, GFP_KERNEL);\n"
                "\tif (!open_v3)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tq6lsm_add_hdr(client, &open_v3->hdr, cmd_size, true);\n"
                "\topen_v3->hdr.opcode = LSM_SESSION_CMD_OPEN_TX_V3;\n"
                "\topen_v3->num_stages = client->num_stages;\n"
                "\tuint32_ptr = &open_v3->num_stages;\n"
                "\tuint32_ptr++;\n"
                "\n"
                "\tfor (; stage_idx < client->num_stages; stage_idx++) {\n"
                "\t\tapp_type = client->stage_cfg[stage_idx].app_type;\n"
                "\t\trc = q6lsm_get_topology_for_app_type(client, app_type, &topology_id);\n"
                "\t\tif (rc) {\n"
                "\t\t\tpr_err(\"%s: failed to get topology for stage %d\\n\",\n"
                "\t\t\t\t __func__, stage_idx);\n"
                "\t\t\tkfree(open_v3);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n",
            ),
            (
                "\tdefault:\n"
                "\t\tpr_err(\"%s:  default err 0x%x\\n\", __func__, client->app_id);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tbreak;\n"
                "\t}\n",
                "\tdefault:\n"
                "\t\tpr_err(\"%s:  default err 0x%x\\n\", __func__, client->app_id);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto done;\n"
                "\t}\n",
            ),
            (
                "\tuint32_t num_keywords = client->num_keywords;\n"
                "\tuint8_t i = 0;\n"
                "\tuint8_t padd_size = 0;\n"
                "\tuint32_t param_size = 0;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (model_id != 0) {\n"
                "\t\t/* No padding is need since the structure is always 4 byte aligend.\n"
                "\t\t * The number \"2\" below represents the first two u32 variables in\n"
                "\t\t * struct lsm_param_multi_snd_model_conf_levels.\n"
                "\t\t */\n"
                "\t\tparam_size = (2 + num_keywords) * sizeof(uint32_t);\n",
                "\tuint32_t num_keywords = client->num_keywords;\n"
                "\tuint32_t i = 0;\n"
                "\tuint8_t padd_size = 0;\n"
                "\tuint32_t param_size = 0;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (model_id != 0) {\n"
                "\t\tif (!client->multi_snd_model_confidence_levels ||\n"
                "\t\t    !num_keywords || num_keywords > MAX_KEYWORDS_SUPPORTED)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t/* No padding is need since the structure is always 4 byte aligend.\n"
                "\t\t * The number \"2\" below represents the first two u32 variables in\n"
                "\t\t * struct lsm_param_multi_snd_model_conf_levels.\n"
                "\t\t */\n"
                "\t\tparam_size = (2 + num_keywords) * sizeof(uint32_t);\n",
            ),
            (
                "\t} else {\n"
                "\t\t/* Data must be 4 byte aligned so add any necessary padding. */\n"
                "\t\tpadd_size = (4 - (num_conf_levels % 4)) - 1;\n",
                "\t} else {\n"
                "\t\tif (!client->confidence_levels || !num_conf_levels ||\n"
                "\t\t    num_conf_levels > U8_MAX)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t/* Data must be 4 byte aligned so add any necessary padding. */\n"
                "\t\tpadd_size = (4 - (num_conf_levels % 4)) - 1;\n",
            ),
            (
                "int q6lsm_set_afe_data_format(uint64_t fe_id, uint16_t afe_data_format)\n"
                "{\n"
                "\tint n = 0, free_session = LSM_INVALID_SESSION_ID;\n"
                "\n"
                "\tif (0 != afe_data_format && 1 != afe_data_format)\n"
                "\t\tgoto done;\n"
                "\n"
                "\tpr_debug(\"%s: afe data is %s\\n\", __func__,\n"
                "\t\t afe_data_format ? \"unprocessed\" : \"processed\");\n"
                "\n"
                "\tfor (n = LSM_MIN_SESSION_ID; n <= LSM_MAX_SESSION_ID; n++) {\n"
                "\t\t/* Save ID of the first available free session */\n"
                "\t\tif (LSM_INVALID_SESSION_ID == free_session &&\n"
                "\t\t    0 == lsm_client_afe_data[n].fe_id)\n"
                "\t\t\tfree_session = n;\n"
                "\n"
                "\t\t/* Find the matching session with fe_id */\n"
                "\t\tif (fe_id == lsm_client_afe_data[n].fe_id) {\n"
                "\t\t\tlsm_client_afe_data[n].unprocessed_data =\n"
                "\t\t\t\t\t\t\tafe_data_format;\n"
                "\t\t\tpr_debug(\"%s: session ID is %d, fe_id is %d\\n\",\n"
                "\t\t\t\t __func__, n, fe_id);\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\t}\n"
                "\t/*\n"
                "\t * When no matching session is found, allocate\n"
                "\t * a new one if a free session is available.\n"
                "\t */\n"
                "\tif (free_session != LSM_INVALID_SESSION_ID) {\n"
                "\t\tlsm_client_afe_data[free_session].fe_id = fe_id;\n"
                "\t\tlsm_client_afe_data[free_session].unprocessed_data =\n"
                "\t\t\t\t\t\t\tafe_data_format;\n"
                "\t\tpr_debug(\"%s: session ID is %d, fe_id is %d\\n\",\n"
                "\t\t\t __func__, free_session, fe_id);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tpr_err(\"%s: all lsm sessions are taken\\n\", __func__);\n"
                "done:\n"
                "\treturn -EINVAL;\n"
                "}\n"
                "EXPORT_SYMBOL(q6lsm_set_afe_data_format);\n"
                "\n"
                "/**\n"
                " * q6lsm_get_afe_data_format -\n"
                " * command to get afe data format\n"
                " *\n"
                " * @fe_id: FrontEnd DAI link ID\n"
                " * @afe_data_format: afe data format\n"
                " *\n"
                " */\n"
                "void q6lsm_get_afe_data_format(uint64_t fe_id, uint16_t *afe_data_format)\n"
                "{\n"
                "\tint n = 0;\n"
                "\n"
                "\tif (NULL == afe_data_format) {\n"
                "\t\tpr_err(\"%s: Pointer afe_data_format is NULL\\n\", __func__);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tfor (n = LSM_MIN_SESSION_ID; n <= LSM_MAX_SESSION_ID; n++) {\n"
                "\t\tif (fe_id == lsm_client_afe_data[n].fe_id) {\n"
                "\t\t\t*afe_data_format =\n"
                "\t\t\t\tlsm_client_afe_data[n].unprocessed_data;\n"
                "\t\t\tpr_debug(\"%s: session: %d, fe_id: %d, afe data: %s\\n\",\n"
                "\t\t\t\t__func__, n, fe_id,\n"
                "\t\t\t\t*afe_data_format ? \"unprocessed\" : \"processed\");\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t}\n"
                "}\n",
                "int q6lsm_set_afe_data_format(uint64_t fe_id, uint16_t afe_data_format)\n"
                "{\n"
                "\tint n = 0, free_session = LSM_INVALID_SESSION_ID;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tif (0 != afe_data_format && 1 != afe_data_format)\n"
                "\t\tgoto done;\n"
                "\n"
                "\tpr_debug(\"%s: afe data is %s\\n\", __func__,\n"
                "\t\t afe_data_format ? \"unprocessed\" : \"processed\");\n"
                "\n"
                "\tspin_lock_irqsave(&lsm_session_lock, flags);\n"
                "\tfor (n = LSM_MIN_SESSION_ID; n <= LSM_MAX_SESSION_ID; n++) {\n"
                "\t\t/* Save ID of the first available free session */\n"
                "\t\tif (LSM_INVALID_SESSION_ID == free_session &&\n"
                "\t\t    0 == lsm_client_afe_data[n].fe_id)\n"
                "\t\t\tfree_session = n;\n"
                "\n"
                "\t\t/* Find the matching session with fe_id */\n"
                "\t\tif (fe_id == lsm_client_afe_data[n].fe_id) {\n"
                "\t\t\tlsm_client_afe_data[n].unprocessed_data =\n"
                "\t\t\t\t\t\t\tafe_data_format;\n"
                "\t\t\tspin_unlock_irqrestore(&lsm_session_lock, flags);\n"
                "\t\t\tpr_debug(\"%s: session ID is %d, fe_id is %llu\\n\",\n"
                "\t\t\t\t __func__, n, fe_id);\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\t}\n"
                "\t/*\n"
                "\t * When no matching session is found, allocate\n"
                "\t * a new one if a free session is available.\n"
                "\t */\n"
                "\tif (free_session != LSM_INVALID_SESSION_ID) {\n"
                "\t\tlsm_client_afe_data[free_session].fe_id = fe_id;\n"
                "\t\tlsm_client_afe_data[free_session].unprocessed_data =\n"
                "\t\t\t\t\t\t\tafe_data_format;\n"
                "\t\tspin_unlock_irqrestore(&lsm_session_lock, flags);\n"
                "\t\tpr_debug(\"%s: session ID is %d, fe_id is %llu\\n\",\n"
                "\t\t\t __func__, free_session, fe_id);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&lsm_session_lock, flags);\n"
                "\n"
                "\tpr_err(\"%s: all lsm sessions are taken\\n\", __func__);\n"
                "done:\n"
                "\treturn -EINVAL;\n"
                "}\n"
                "EXPORT_SYMBOL(q6lsm_set_afe_data_format);\n"
                "\n"
                "/**\n"
                " * q6lsm_get_afe_data_format -\n"
                " * command to get afe data format\n"
                " *\n"
                " * @fe_id: FrontEnd DAI link ID\n"
                " * @afe_data_format: afe data format\n"
                " *\n"
                " */\n"
                "void q6lsm_get_afe_data_format(uint64_t fe_id, uint16_t *afe_data_format)\n"
                "{\n"
                "\tint n = 0;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tif (NULL == afe_data_format) {\n"
                "\t\tpr_err(\"%s: Pointer afe_data_format is NULL\\n\", __func__);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tspin_lock_irqsave(&lsm_session_lock, flags);\n"
                "\tfor (n = LSM_MIN_SESSION_ID; n <= LSM_MAX_SESSION_ID; n++) {\n"
                "\t\tif (fe_id == lsm_client_afe_data[n].fe_id) {\n"
                "\t\t\t*afe_data_format =\n"
                "\t\t\t\tlsm_client_afe_data[n].unprocessed_data;\n"
                "\t\t\tspin_unlock_irqrestore(&lsm_session_lock, flags);\n"
                "\t\t\tpr_debug(\"%s: session: %d, fe_id: %llu, afe data: %s\\n\",\n"
                "\t\t\t\t__func__, n, fe_id,\n"
                "\t\t\t\t*afe_data_format ? \"unprocessed\" : \"processed\");\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&lsm_session_lock, flags);\n"
                "}\n",
            ),
            (
                "\tif (ch_cnt > LSM_V3P0_MAX_NUM_CHANNELS) {\n"
                "\t\tpr_err(\"%s: invalid num_chan %d\\n\", __func__, ch_cnt);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (ch_cnt <= 0 || ch_cnt > LSM_V3P0_MAX_NUM_CHANNELS) {\n"
                "\t\tpr_err(\"%s: invalid num_chan %d\\n\", __func__, ch_cnt);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tmedia_fmt.sample_rate = in_param.sample_rate;\n"
                "\tmedia_fmt.num_channels = in_param.num_chs;\n"
                "\tmedia_fmt.bit_width = in_param.sample_size;\n"
                "\trc = q6lsm_arrange_mch_map(media_fmt.channel_mapping,\n"
                "\t\t\t\t   media_fmt.num_channels);\n",
                "\tmedia_fmt.sample_rate = in_param.sample_rate;\n"
                "\tmedia_fmt.num_channels = in_param.num_chs;\n"
                "\tmedia_fmt.bit_width = in_param.sample_size;\n"
                "\tif (!media_fmt.num_channels ||\n"
                "\t    media_fmt.num_channels > LSM_MAX_NUM_CHANNELS) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto err_ret;\n"
                "\t}\n"
                "\trc = q6lsm_arrange_mch_map(media_fmt.channel_mapping,\n"
                "\t\t\t\t   media_fmt.num_channels);\n",
            ),
            (
                "\tmemset(&media_fmt_v2_hdr, 0, sizeof(media_fmt_v2_hdr));\n"
                "\n"
                "\tparam_len = sizeof(*media_fmt_v2) +\n"
                "\t\t    (sizeof(uint8_t) * in_param->num_chs);\n",
                "\tmemset(&media_fmt_v2_hdr, 0, sizeof(media_fmt_v2_hdr));\n"
                "\n"
                "\tif (!in_param->num_chs ||\n"
                "\t    in_param->num_chs > LSM_V3P0_MAX_NUM_CHANNELS)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tparam_len = sizeof(*media_fmt_v2) +\n"
                "\t\t    (sizeof(uint8_t) * in_param->num_chs);\n",
            ),
            (
                "static int q6lsm_send_cal(struct lsm_client *client,\n"
                "\t\t\tu32 set_params_opcode, struct lsm_params_info_v2 *p_info)\n"
                "{\n"
                "\tint rc = 0, stage_idx = p_info->stage_idx;\n"
                "\tstruct mem_mapping_hdr mem_hdr;\n"
                "\tdma_addr_t lsm_cal_phy_addr;\n"
                "\n"
                "\tmemset(&mem_hdr, 0, sizeof(mem_hdr));\n"
                "\n"
                "\tpr_debug(\"%s: Session id %d\\n\", __func__, client->session);\n"
                "\tif (CHECK_SESSION(client->session)) {\n"
                "\t\tpr_err(\"%s: session[%d]\", __func__, client->session);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tlsm_cal_phy_addr = client->stage_cfg[stage_idx].cal_info.phys;\n",
                "static int q6lsm_send_cal(struct lsm_client *client,\n"
                "\t\t\tu32 set_params_opcode, struct lsm_params_info_v2 *p_info)\n"
                "{\n"
                "\tint rc = 0, stage_idx;\n"
                "\tstruct mem_mapping_hdr mem_hdr;\n"
                "\tdma_addr_t lsm_cal_phy_addr;\n"
                "\n"
                "\tif (!client || !p_info ||\n"
                "\t    p_info->stage_idx >= ARRAY_SIZE(client->stage_cfg))\n"
                "\t\treturn -EINVAL;\n"
                "\tstage_idx = p_info->stage_idx;\n"
                "\tmemset(&mem_hdr, 0, sizeof(mem_hdr));\n"
                "\n"
                "\tpr_debug(\"%s: Session id %d\\n\", __func__, client->session);\n"
                "\tif (CHECK_SESSION(client->session)) {\n"
                "\t\tpr_err(\"%s: session[%d]\", __func__, client->session);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tlsm_cal_phy_addr = client->stage_cfg[stage_idx].cal_info.phys;\n",
            ),
            (
                "static int q6lsm_snd_cal_free(struct lsm_client *client,\n"
                "\t\t\tstruct lsm_params_info_v2 *p_info)\n"
                "{\n"
                "\tint rc = 0, stage_idx = p_info->stage_idx;\n"
                "\tstruct lsm_cal_data_info *cal = NULL;\n"
                "\n"
                "\tif (!client->stage_cfg[stage_idx].cal_info.data)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tmutex_lock(&client->cmd_lock);\n"
                "\tcal = &client->stage_cfg[stage_idx].cal_info;\n"
                "\tif (cal->mem_map_handle != 0) {\n"
                "\t\trc = q6lsm_memory_unmap_regions(client, cal->mem_map_handle);\n"
                "\t\tif (rc)\n"
                "\t\t\tpr_err(\"%s: CMD Memory_unmap_regions failed %d\\n\",\n"
                "\t\t\t\t\t__func__, rc);\n"
                "\t\tcal->mem_map_handle = 0;\n"
                "\t}\n"
                "\tmsm_audio_ion_free(cal->dma_buf);\n",
                "static int q6lsm_snd_cal_free(struct lsm_client *client,\n"
                "\t\t\tstruct lsm_params_info_v2 *p_info)\n"
                "{\n"
                "\tint rc = 0, stage_idx;\n"
                "\tstruct lsm_cal_data_info *cal = NULL;\n"
                "\n"
                "\tif (!client || !p_info ||\n"
                "\t    p_info->stage_idx >= ARRAY_SIZE(client->stage_cfg))\n"
                "\t\treturn -EINVAL;\n"
                "\tstage_idx = p_info->stage_idx;\n"
                "\tif (!client->stage_cfg[stage_idx].cal_info.data)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tmutex_lock(&client->cmd_lock);\n"
                "\tcal = &client->stage_cfg[stage_idx].cal_info;\n"
                "\tif (cal->mem_map_handle != 0) {\n"
                "\t\trc = q6lsm_memory_unmap_regions(client, cal->mem_map_handle);\n"
                "\t\tif (rc)\n"
                "\t\t\tpr_err(\"%s: CMD Memory_unmap_regions failed %d\\n\",\n"
                "\t\t\t\t\t__func__, rc);\n"
                "\t\tcal->mem_map_handle = 0;\n"
                "\t}\n"
                "\tif (cal->dma_buf)\n"
                "\t\tmsm_audio_ion_free(cal->dma_buf);\n",
            ),
            (
                "\tint app_type, stage_idx = p_info->stage_idx;\n"
                "\tbool cal_block_found = false;\n"
                "\n"
                "\tapp_type = client->stage_cfg[stage_idx].app_type;\n"
                "\tpr_debug(\"%s: app_type %d, stage_idx %d\\n\",\n"
                "\t\t\t__func__, app_type, stage_idx);\n"
                "\n"
                "\tmutex_lock(&client->cmd_lock);\n"
                "\tmutex_lock(&lsm_common.cal_data[LSM_CAL_IDX]->lock);\n"
                "\tlist_for_each(ptr, &lsm_common.cal_data[LSM_CAL_IDX]->cal_blocks) {\n"
                "\t\tcal_block = list_entry(ptr, struct cal_block_data, list);\n"
                "\t\tlsm_cal_info = (struct audio_cal_info_lsm *)\n"
                "\t\t\t\t\t\t(cal_block) ? cal_block->cal_info : NULL;\n"
                "\t\tif ((cal_block && cal_block->cal_data.paddr) &&\n"
                "\t\t\t(lsm_cal_info != NULL) &&\n"
                "\t\t\t(app_type == 0 || app_type == lsm_cal_info->app_type)) {\n"
                "\t\t\tcal_block_found = true;\n"
                "\t\t\tlen = cal_block->cal_data.size;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (!cal_block_found) {\n"
                "\t\tpr_info(\"%s: cal not found for stage_idx %d\\n\", __func__, stage_idx);\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tif (!len) {\n"
                "\t\tpr_debug(\"%s: cal size is 0, for stage_idx %d\\n\", __func__, stage_idx);\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tcal = &client->stage_cfg[stage_idx].cal_info;\n"
                "\tif (cal->data) {\n"
                "\t\tpr_debug(\"%s: cal data for stage_idx(%d) is already set \\n\",\n"
                "\t\t\t__func__, stage_idx);\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tcal->size = len;\n"
                "\ttotal_mem = PAGE_ALIGN(len);\n"
                "\tpr_debug(\"%s: cal info data size %zd Total mem %zd, stage_idx %d\\n\",\n"
                "\t\t __func__, len, total_mem, stage_idx);\n"
                "\n"
                "\trc = msm_audio_ion_alloc(&cal->dma_buf, total_mem,\n"
                "\t\t\t&cal->phys, &len, &cal->data);\n"
                "\tif (rc) {\n"
                "\t\tpr_err(\"%s: Audio ION alloc is failed for stage_idx %d, rc = %d\\n\",\n"
                "\t\t\t__func__, stage_idx, rc);\n"
                "\t\tcal->dma_buf = NULL;\n"
                "\t\tcal->data = NULL;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tmemcpy(cal->data, (uint32_t *)cal_block->cal_data.kvaddr, cal->size);\n"
                "\tmutex_unlock(&lsm_common.cal_data[LSM_CAL_IDX]->lock);\n"
                "\tmutex_unlock(&client->cmd_lock);\n"
                "\trc = q6lsm_memory_map_regions(client, cal->phys, len, &cal->mem_map_handle);\n"
                "\tif (rc) {\n"
                "\t\tpr_err(\"%s: CMD Memory_map_regions failed for stage_idx %d, rc = %d\\n\",\n"
                "\t\t\t__func__, stage_idx, rc);\n"
                "\t\tcal->mem_map_handle = 0;\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "exit:\n"
                "\tmutex_unlock(&client->cmd_lock);\n"
                "\tmutex_unlock(&lsm_common.cal_data[LSM_CAL_IDX]->lock);\n"
                "fail:\n"
                "\tq6lsm_snd_cal_free(client, p_info);\n"
                "\treturn rc;\n",
                "\tint app_type, stage_idx;\n"
                "\tbool cal_block_found = false;\n"
                "\n"
                "\tif (!client || !p_info ||\n"
                "\t    p_info->stage_idx >= ARRAY_SIZE(client->stage_cfg))\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!lsm_common.cal_data[LSM_CAL_IDX])\n"
                "\t\treturn 0;\n"
                "\tstage_idx = p_info->stage_idx;\n"
                "\tapp_type = client->stage_cfg[stage_idx].app_type;\n"
                "\tpr_debug(\"%s: app_type %d, stage_idx %d\\n\",\n"
                "\t\t\t__func__, app_type, stage_idx);\n"
                "\n"
                "\tmutex_lock(&client->cmd_lock);\n"
                "\tmutex_lock(&lsm_common.cal_data[LSM_CAL_IDX]->lock);\n"
                "\tlist_for_each(ptr, &lsm_common.cal_data[LSM_CAL_IDX]->cal_blocks) {\n"
                "\t\tcal_block = list_entry(ptr, struct cal_block_data, list);\n"
                "\t\tlsm_cal_info = (struct audio_cal_info_lsm *)\n"
                "\t\t\t\t(cal_block ? cal_block->cal_info : NULL);\n"
                "\t\tif ((cal_block && cal_block->cal_data.paddr) &&\n"
                "\t\t\t(lsm_cal_info != NULL) &&\n"
                "\t\t\t(app_type == 0 || app_type == lsm_cal_info->app_type)) {\n"
                "\t\t\tcal_block_found = true;\n"
                "\t\t\tlen = cal_block->cal_data.size;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (!cal_block_found) {\n"
                "\t\tpr_info(\"%s: cal not found for stage_idx %d\\n\", __func__, stage_idx);\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tif (!len || !cal_block->cal_data.kvaddr ||\n"
                "\t    len > cal_block->map_data.map_size || PAGE_ALIGN(len) < len) {\n"
                "\t\tpr_debug(\"%s: cal size invalid (%zu) for stage_idx %d\\n\",\n"
                "\t\t\t __func__, len, stage_idx);\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tcal = &client->stage_cfg[stage_idx].cal_info;\n"
                "\tif (cal->data) {\n"
                "\t\tpr_debug(\"%s: cal data for stage_idx(%d) is already set \\n\",\n"
                "\t\t\t__func__, stage_idx);\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tcal->size = len;\n"
                "\ttotal_mem = PAGE_ALIGN(len);\n"
                "\tpr_debug(\"%s: cal info data size %zd Total mem %zd, stage_idx %d\\n\",\n"
                "\t\t __func__, len, total_mem, stage_idx);\n"
                "\n"
                "\trc = msm_audio_ion_alloc(&cal->dma_buf, total_mem,\n"
                "\t\t\t&cal->phys, &len, &cal->data);\n"
                "\tif (rc) {\n"
                "\t\tpr_err(\"%s: Audio ION alloc is failed for stage_idx %d, rc = %d\\n\",\n"
                "\t\t\t__func__, stage_idx, rc);\n"
                "\t\tcal->dma_buf = NULL;\n"
                "\t\tcal->data = NULL;\n"
                "\t\tcal->size = 0;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tmemcpy(cal->data, (uint32_t *)cal_block->cal_data.kvaddr, cal->size);\n"
                "\tmutex_unlock(&lsm_common.cal_data[LSM_CAL_IDX]->lock);\n"
                "\tmutex_unlock(&client->cmd_lock);\n"
                "\trc = q6lsm_memory_map_regions(client, cal->phys, len, &cal->mem_map_handle);\n"
                "\tif (rc) {\n"
                "\t\tpr_err(\"%s: CMD Memory_map_regions failed for stage_idx %d, rc = %d\\n\",\n"
                "\t\t\t__func__, stage_idx, rc);\n"
                "\t\tcal->mem_map_handle = 0;\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "exit:\n"
                "\tmutex_unlock(&lsm_common.cal_data[LSM_CAL_IDX]->lock);\n"
                "\tmutex_unlock(&client->cmd_lock);\n"
                "\treturn rc;\n"
                "fail:\n"
                "\tq6lsm_snd_cal_free(client, p_info);\n"
                "\treturn rc;\n",
            ),
            (
                "int q6lsm_snd_model_buf_free(struct lsm_client *client,\n"
                "\t\t\t     struct lsm_params_info_v2 *p_info,\n"
                "\t\t\t     struct lsm_sound_model *sm)\n"
                "{\n"
                "\tint rc = 0, stage_idx = p_info->stage_idx;\n"
                "\n"
                "\tpr_debug(\"%s: Session id %d\\n\", __func__, client->session);\n"
                "\tif (CHECK_SESSION(client->session)) {\n"
                "\t\tpr_err(\"%s: session[%d]\", __func__, client->session);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (p_info->param_type == LSM_DEREG_SND_MODEL &&\n"
                "\t    !client->stage_cfg[stage_idx].sound_model.data)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tmutex_lock(&client->cmd_lock);\n"
                "\tif (sm->mem_map_handle != 0) {\n"
                "\t\trc = q6lsm_memory_unmap_regions(client, sm->mem_map_handle);\n"
                "\t\tif (rc)\n"
                "\t\t\tpr_err(\"%s: CMD Memory_unmap_regions failed %d\\n\",\n"
                "\t\t\t\t__func__, rc);\n"
                "\t\tsm->mem_map_handle = 0;\n"
                "\t}\n"
                "\tmsm_audio_ion_free(sm->dma_buf);\n",
                "int q6lsm_snd_model_buf_free(struct lsm_client *client,\n"
                "\t\t\t     struct lsm_params_info_v2 *p_info,\n"
                "\t\t\t     struct lsm_sound_model *sm)\n"
                "{\n"
                "\tint rc = 0, stage_idx;\n"
                "\n"
                "\tif (!client || !p_info || !sm ||\n"
                "\t    p_info->stage_idx >= ARRAY_SIZE(client->stage_cfg))\n"
                "\t\treturn -EINVAL;\n"
                "\tstage_idx = p_info->stage_idx;\n"
                "\tpr_debug(\"%s: Session id %d\\n\", __func__, client->session);\n"
                "\tif (CHECK_SESSION(client->session)) {\n"
                "\t\tpr_err(\"%s: session[%d]\", __func__, client->session);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (p_info->param_type == LSM_DEREG_SND_MODEL &&\n"
                "\t    !client->stage_cfg[stage_idx].sound_model.data)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tmutex_lock(&client->cmd_lock);\n"
                "\tif (sm->mem_map_handle != 0) {\n"
                "\t\trc = q6lsm_memory_unmap_regions(client, sm->mem_map_handle);\n"
                "\t\tif (rc)\n"
                "\t\t\tpr_err(\"%s: CMD Memory_unmap_regions failed %d\\n\",\n"
                "\t\t\t\t__func__, rc);\n"
                "\t\tsm->mem_map_handle = 0;\n"
                "\t}\n"
                "\tif (sm->dma_buf)\n"
                "\t\tmsm_audio_ion_free(sm->dma_buf);\n",
            ),
            (
                "\t\tif (sid < LSM_MIN_SESSION_ID || sid > LSM_MAX_SESSION_ID)\n"
                "\t\t\tpr_err(\"%s: Invalid session %d\\n\", __func__, sid);\n"
                "\t\tapr_reset(lsm_common.apr);\n"
                "\t\tlsm_common.apr = NULL;\n",
                "\t\tif (sid < LSM_MIN_SESSION_ID || sid > LSM_MAX_SESSION_ID)\n"
                "\t\t\tpr_err(\"%s: Invalid session %d\\n\", __func__, sid);\n"
                "\t\tif (lsm_common.apr) {\n"
                "\t\t\tapr_reset(lsm_common.apr);\n"
                "\t\t\tlsm_common.apr = NULL;\n"
                "\t\t}\n",
            ),
            (
                "\tif (data->payload_size < (2 * sizeof(uint16_t))) {\n"
                "\t\tpr_err(\"%s: payload has invalid size[%d]\\n\", __func__,\n"
                "\t\t\tdata->payload_size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tcommand = payload[0];\n"
                "\tretcode = payload[1];\n",
                "\tif (!payload || data->payload_size < (2 * sizeof(uint16_t))) {\n"
                "\t\tpr_err(\"%s: payload has invalid size[%d]\\n\", __func__,\n"
                "\t\t\tdata->payload_size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tcommand = payload[0];\n"
                "\tretcode = (data->payload_size >= 2 * sizeof(uint32_t)) ? payload[1] : 0;\n",
            ),
            (
                "\tcase APR_BASIC_RSP_RESULT:\n"
                "\t\tswitch (command) {\n",
                "\tcase APR_BASIC_RSP_RESULT:\n"
                "\t\tif (data->payload_size < 2 * sizeof(uint32_t))\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tswitch (command) {\n",
            ),
            (
                "int q6lsm_snd_model_buf_alloc(struct lsm_client *client, size_t len,\n"
                "\t\t\t      struct lsm_params_info_v2 *p_info,\n"
                "\t\t\t      struct lsm_sound_model *sm)\n"
                "{\n"
                "\tint rc = -EINVAL, stage_idx = p_info->stage_idx;\n"
                "\tint model_id = p_info->model_id;\n"
                "\tsize_t total_mem = 0;\n"
                "\n"
                "\tif (!client)\n"
                "\t\treturn rc;\n"
                "\n"
                "\tpr_debug(\"%s:Snd Model len %zd, stage_idx %d, model_id %d\\n\",\n"
                "\t\t __func__, len, stage_idx, model_id);\n"
                "\n"
                "\tmutex_lock(&client->cmd_lock);\n"
                "\tif (!sm->data) {\n"
                "\t\t/*\n"
                "\t\t * If sound model is sent as set_param, i.e. param_id != 0,\n"
                "\t\t * Then memory needs to be allocated for\n"
                "\t\t * set_param payload as well.\n"
                "\t\t */\n"
                "\t\tif (p_info->param_id != 0)\n"
                "\t\t\tlen += sizeof(union param_hdrs);\n"
                "\n"
                "\t\tsm->size = len;\n"
                "\t\ttotal_mem = PAGE_ALIGN(len);\n"
                "\t\tpr_debug(\"%s: sm param size %zd Total mem %zd, stage_idx %d\\n\",\n"
                "\t\t\t\t __func__, len, total_mem, stage_idx);\n"
                "\t\trc = msm_audio_ion_alloc(&sm->dma_buf, total_mem,\n"
                "\t\t\t\t\t &sm->phys, &len, &sm->data);\n"
                "\t\tif (rc) {\n"
                "\t\t\tpr_err(\"%s: Audio ION alloc is failed, rc = %d, stage_idx = %d\\n\",\n"
                "\t\t\t\t__func__, rc, stage_idx);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tpr_err(\"%s: sound model busy, stage_idx %d\\n\", __func__, stage_idx);\n"
                "\t\trc = -EBUSY;\n"
                "\t\tgoto fail;\n"
                "\t}\n",
                "int q6lsm_snd_model_buf_alloc(struct lsm_client *client, size_t len,\n"
                "\t\t\t      struct lsm_params_info_v2 *p_info,\n"
                "\t\t\t      struct lsm_sound_model *sm)\n"
                "{\n"
                "\tint rc = -EINVAL, stage_idx;\n"
                "\tint model_id;\n"
                "\tsize_t total_mem = 0;\n"
                "\n"
                "\tif (!client || !p_info || !sm || !len ||\n"
                "\t    p_info->stage_idx >= ARRAY_SIZE(client->stage_cfg))\n"
                "\t\treturn rc;\n"
                "\tstage_idx = p_info->stage_idx;\n"
                "\tmodel_id = p_info->model_id;\n"
                "\n"
                "\tpr_debug(\"%s:Snd Model len %zd, stage_idx %d, model_id %d\\n\",\n"
                "\t\t __func__, len, stage_idx, model_id);\n"
                "\n"
                "\tmutex_lock(&client->cmd_lock);\n"
                "\tif (!sm->data) {\n"
                "\t\t/*\n"
                "\t\t * If sound model is sent as set_param, i.e. param_id != 0,\n"
                "\t\t * Then memory needs to be allocated for\n"
                "\t\t * set_param payload as well.\n"
                "\t\t */\n"
                "\t\tif (p_info->param_id != 0) {\n"
                "\t\t\tif (len > SIZE_MAX - sizeof(union param_hdrs) - PAGE_SIZE) {\n"
                "\t\t\t\tmutex_unlock(&client->cmd_lock);\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t\tlen += sizeof(union param_hdrs);\n"
                "\t\t}\n"
                "\t\ttotal_mem = PAGE_ALIGN(len);\n"
                "\t\tif (total_mem < len) {\n"
                "\t\t\tmutex_unlock(&client->cmd_lock);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tsm->size = len;\n"
                "\t\tpr_debug(\"%s: sm param size %zd Total mem %zd, stage_idx %d\\n\",\n"
                "\t\t\t\t __func__, len, total_mem, stage_idx);\n"
                "\t\trc = msm_audio_ion_alloc(&sm->dma_buf, total_mem,\n"
                "\t\t\t\t\t &sm->phys, &len, &sm->data);\n"
                "\t\tif (rc) {\n"
                "\t\t\tpr_err(\"%s: Audio ION alloc is failed, rc = %d, stage_idx = %d\\n\",\n"
                "\t\t\t\t__func__, rc, stage_idx);\n"
                "\t\t\tsm->size = 0;\n"
                "\t\t\tmutex_unlock(&client->cmd_lock);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tpr_err(\"%s: sound model busy, stage_idx %d\\n\", __func__, stage_idx);\n"
                "\t\tmutex_unlock(&client->cmd_lock);\n"
                "\t\treturn -EBUSY;\n"
                "\t}\n",
            ),
            (
                "\tmemset(&param_info, 0, sizeof(param_info));\n"
                "\n"
                "\tswitch (param_type) {\n"
                "\tcase LSM_ENDPOINT_DETECT_THRESHOLD: {\n",
                "\tif (!client || !p_info)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmemset(&param_info, 0, sizeof(param_info));\n"
                "\n"
                "\tswitch (param_type) {\n"
                "\tcase LSM_ENDPOINT_DETECT_THRESHOLD: {\n"
                "\t\tif (!data)\n"
                "\t\t\treturn -EINVAL;\n",
            ),
            (
                "\tcase LSM_OPERATION_MODE: {\n"
                "\t\tstruct snd_lsm_detect_mode *det_mode = data;\n",
                "\tcase LSM_OPERATION_MODE: {\n"
                "\t\tstruct snd_lsm_detect_mode *det_mode = data;\n"
                "\n"
                "\t\tif (!det_mode)\n"
                "\t\t\treturn -EINVAL;\n",
            ),
            (
                "\tcase LSM_GAIN: {\n"
                "\t\tstruct snd_lsm_gain *lsm_gain = (struct snd_lsm_gain *) data;\n",
                "\tcase LSM_GAIN: {\n"
                "\t\tstruct snd_lsm_gain *lsm_gain = (struct snd_lsm_gain *) data;\n"
                "\n"
                "\t\tif (!lsm_gain)\n"
                "\t\t\treturn -EINVAL;\n",
            ),
            (
                "\tcase LSM_POLLING_ENABLE: {\n"
                "\t\tstruct snd_lsm_poll_enable *lsm_poll_enable =\n"
                "\t\t\t\t(struct snd_lsm_poll_enable *) data;\n",
                "\tcase LSM_POLLING_ENABLE: {\n"
                "\t\tstruct snd_lsm_poll_enable *lsm_poll_enable =\n"
                "\t\t\t\t(struct snd_lsm_poll_enable *) data;\n"
                "\n"
                "\t\tif (!lsm_poll_enable)\n"
                "\t\t\treturn -EINVAL;\n",
            ),
            (
                "\t\tmemset(&mem_hdr, 0, sizeof(mem_hdr));\n"
                "\n"
                "\t\tif (q6common_is_instance_id_supported())\n",
                "\t\tif (p_info->stage_idx >= ARRAY_SIZE(client->stage_cfg))\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tmemset(&mem_hdr, 0, sizeof(mem_hdr));\n"
                "\n"
                "\t\tif (q6common_is_instance_id_supported())\n",
            ),
            (
                "\t\tif (param_type == LSM_DEREG_MULTI_SND_MODEL) {\n"
                "\t\t\tparam_info.param_size = p_info->param_size;\n"
                "\t\t\trc = q6lsm_pack_and_set_params(client, &param_info,\n"
                "\t\t\t\t\t\t\t(uint8_t *)&p_info->model_id,\n"
                "\t\t\t\t\t\t\tLSM_SESSION_CMD_SET_PARAMS_V2);\n",
                "\t\tif (param_type == LSM_DEREG_MULTI_SND_MODEL) {\n"
                "\t\t\tif (p_info->param_size > sizeof(p_info->model_id))\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\tparam_info.param_size = p_info->param_size;\n"
                "\t\t\trc = q6lsm_pack_and_set_params(client, &param_info,\n"
                "\t\t\t\t\t\t\t(uint8_t *)&p_info->model_id,\n"
                "\t\t\t\t\t\t\tLSM_SESSION_CMD_SET_PARAMS_V2);\n",
            ),
            (
                "\tcase LSM_CUSTOM_PARAMS: {\n"
                "\t\tu32 param_size = p_info->param_size;\n"
                "\n"
                "\t\t/* Check minimum size, V2 structure is smaller than V3 */\n"
                "\t\tif (param_size < sizeof(struct param_hdr_v2)) {\n",
                "\tcase LSM_CUSTOM_PARAMS: {\n"
                "\t\tu32 param_size = p_info->param_size;\n"
                "\n"
                "\t\t/* Check minimum size, V2 structure is smaller than V3 */\n"
                "\t\tif (!data || param_size < sizeof(struct param_hdr_v2)) {\n",
            ),
            (
                "\tcase LSM_DET_EVENT_TYPE: {\n"
                "\t\tstruct lsm_param_det_event_type det_event_type;\n"
                "\t\tstruct snd_lsm_det_event_type *det_event_data =\n"
                "\t\t\t\t\t(struct snd_lsm_det_event_type *)data;\n"
                "\n"
                "\t\tparam_info.module_id = p_info->module_id;\n",
                "\tcase LSM_DET_EVENT_TYPE: {\n"
                "\t\tstruct lsm_param_det_event_type det_event_type;\n"
                "\t\tstruct snd_lsm_det_event_type *det_event_data =\n"
                "\t\t\t\t\t(struct snd_lsm_det_event_type *)data;\n"
                "\n"
                "\t\tif (!det_event_data)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tparam_info.module_id = p_info->module_id;\n",
            ),
            (
                "\tdefault:\n"
                "\t\tpr_err(\"%s: wrong param_type 0x%x\\n\",\n"
                "\t\t\t__func__, p_info->param_type);\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n"
                "}\n"
                "EXPORT_SYMBOL(q6lsm_set_one_param);\n"
                "\n"
                "int q6lsm_get_one_param(struct lsm_client *client,\n"
                "\t\tstruct lsm_params_get_info *p_info,\n"
                "\t\tuint32_t param_type)\n"
                "{\n"
                "\tstruct param_hdr_v3 param_info;\n"
                "\tint rc = 0;\n"
                "\tbool iid_supported = q6common_is_instance_id_supported();\n"
                "\n"
                "\tmemset(&param_info, 0, sizeof(param_info));\n",
                "\tdefault:\n"
                "\t\tpr_err(\"%s: wrong param_type 0x%x\\n\",\n"
                "\t\t\t__func__, p_info->param_type);\n"
                "\t\trc = -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n"
                "}\n"
                "EXPORT_SYMBOL(q6lsm_set_one_param);\n"
                "\n"
                "int q6lsm_get_one_param(struct lsm_client *client,\n"
                "\t\tstruct lsm_params_get_info *p_info,\n"
                "\t\tuint32_t param_type)\n"
                "{\n"
                "\tstruct param_hdr_v3 param_info;\n"
                "\tint rc = 0;\n"
                "\tbool iid_supported = q6common_is_instance_id_supported();\n"
                "\n"
                "\tif (!client || !p_info)\n"
                "\t\treturn -EINVAL;\n"
                "\tmemset(&param_info, 0, sizeof(param_info));\n",
            ),
            (
                "\tdefault:\n"
                "\t\tpr_err(\"%s: wrong param_type 0x%x\\n\",\n"
                "\t\t\t__func__, p_info->param_type);\n"
                "\t}\n"
                "\treturn rc;\n"
                "}\n"
                "EXPORT_SYMBOL(q6lsm_get_one_param);\n",
                "\tdefault:\n"
                "\t\tpr_err(\"%s: wrong param_type 0x%x\\n\",\n"
                "\t\t\t__func__, p_info->param_type);\n"
                "\t\trc = -EINVAL;\n"
                "\t}\n"
                "\treturn rc;\n"
                "}\n"
                "EXPORT_SYMBOL(q6lsm_get_one_param);\n",
            ),
            (
                "\tif (!client) {\n"
                "\t\tpr_err(\"%s: invalid param client %pK\\n\", __func__, client);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/* enable/disable lab on dsp */\n",
                "\tif (!client || !p_info) {\n"
                "\t\tpr_err(\"%s: invalid param client %pK\\n\", __func__, client);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/* enable/disable lab on dsp */\n",
            ),
            (
                "\tstruct lsm_hw_params *out_params = &client->out_hw_params;\n"
                "\tint i, rc = 0, param_len = 0;\n"
                "\n"
                "\tparam_len = sizeof(*lab_out_cfg) +\n"
                "\t\t    sizeof(u8) * out_params->num_chs;\n",
                "\tstruct lsm_hw_params *out_params;\n"
                "\tint i, rc = 0, param_len = 0;\n"
                "\n"
                "\tif (!client || !ch_map || !p_info)\n"
                "\t\treturn -EINVAL;\n"
                "\tout_params = &client->out_hw_params;\n"
                "\tif (!out_params->num_chs ||\n"
                "\t    out_params->num_chs > LSM_V3P0_MAX_NUM_CHANNELS)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tparam_len = sizeof(*lab_out_cfg) +\n"
                "\t\t    sizeof(u8) * out_params->num_chs;\n",
            ),
            (
                "\t\tallocate_size = out_params->period_count *\n"
                "\t\t\t\tout_params->buf_sz;\n"
                "\t\tallocate_size = PAGE_ALIGN(allocate_size);\n"
                "\t\tclient->lab_buffer =\n"
                "\t\t\tkzalloc(sizeof(struct lsm_lab_buffer) *\n"
                "\t\t\tout_params->period_count, GFP_KERNEL);\n",
                "\t\tif (!out_params->period_count || !out_params->buf_sz ||\n"
                "\t\t    check_mul_overflow((size_t)out_params->period_count,\n"
                "\t\t\t\t       (size_t)out_params->buf_sz,\n"
                "\t\t\t\t       &allocate_size) ||\n"
                "\t\t    PAGE_ALIGN(allocate_size) < allocate_size)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tallocate_size = PAGE_ALIGN(allocate_size);\n"
                "\t\tclient->lab_buffer =\n"
                "\t\t\tkcalloc(out_params->period_count,\n"
                "\t\t\t\tsizeof(struct lsm_lab_buffer), GFP_KERNEL);\n",
            ),
            (
                "\t} else {\n"
                "\t\tret = q6lsm_memory_unmap_regions(client,\n"
                "\t\t\tclient->lab_buffer[0].mem_map_handle);\n",
                "\t} else {\n"
                "\t\tif (!client->lab_buffer)\n"
                "\t\t\treturn 0;\n"
                "\t\tret = q6lsm_memory_unmap_regions(client,\n"
                "\t\t\tclient->lab_buffer[0].mem_map_handle);\n",
            ),
        ],
    )
