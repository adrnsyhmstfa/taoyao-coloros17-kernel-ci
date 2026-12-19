"""Round 10 Wave 1A deep semantic audit fixes: camera core, crm, sync, smmu, utils.

Covers 21 modified files out of 23 audited compiled sources across
techpack/camera/drivers/ (2 clean: camera_main.c, cam_trace.c):
  1. cam_core/cam_context.c
  2. cam_core/cam_context_utils.c
  3. cam_core/cam_node.c
  4. cam_core/cam_subdev.c
  5. cam_req_mgr/cam_mem_mgr.c
  6. cam_req_mgr/cam_req_mgr_core.c
  7. cam_req_mgr/cam_req_mgr_debug.c
  8. cam_req_mgr/cam_req_mgr_dev.c
  9. cam_req_mgr/cam_req_mgr_timer.c
 10. cam_req_mgr/cam_req_mgr_util.c
 11. cam_req_mgr/cam_req_mgr_workq.c
 12. cam_sync/cam_sync.c
 13. cam_sync/cam_sync_util.c
 14. cam_smmu/cam_smmu_api.c
 15. cam_utils/cam_common_util.c
 16. cam_utils/cam_compat.c
 17. cam_utils/cam_debug_util.c
 18. cam_utils/cam_io_util.c
 19. cam_utils/cam_packet_util.c
 20. cam_utils/cam_soc_icc.c
 21. cam_utils/cam_soc_util.c
"""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 10 Wave 1A camera audit fixes."""
    # =========================================================================
    # 1. techpack/camera/drivers/cam_core/cam_context.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_core/cam_context.c",
        "/* COS17_R10_W1A_CAM_CONTEXT_FIX */",
        "cam_context.c NULL/state bounds guards and acquire failure req-list preservation",
        [
            (
                "\tif (!ctx || !ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (ctx->state_machine[ctx->state].irq_ops)",
                "\tif (!ctx || !ctx->state_machine || /* COS17_R10_W1A_CAM_CONTEXT_FIX */\n"
                "\t\t(unsigned int)ctx->state >= CAM_CTX_STATE_MAX) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (ctx->state_machine[ctx->state].irq_ops)",
            ),
            (
                "int cam_context_shutdown(struct cam_context *ctx)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct cam_release_dev_cmd cmd;\n"
                "\n"
                "\tif (ctx->state > CAM_CTX_AVAILABLE && ctx->state < CAM_CTX_STATE_MAX) {",
                "int cam_context_shutdown(struct cam_context *ctx)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct cam_release_dev_cmd cmd;\n"
                "\n"
                "\tif (!ctx)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (ctx->state > CAM_CTX_AVAILABLE && ctx->state < CAM_CTX_STATE_MAX) {",
            ),
            (
                "int cam_context_handle_crm_get_dev_info(struct cam_context *ctx,\n"
                "\tstruct cam_req_mgr_device_info *info)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\tif (!ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!info) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Invalid get device info payload\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif (ctx->state_machine[ctx->state].crm_ops.get_dev_info) {",
                "int cam_context_handle_crm_get_dev_info(struct cam_context *ctx,\n"
                "\tstruct cam_req_mgr_device_info *info)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\tif (!ctx || !ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!info) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Invalid get device info payload\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif ((unsigned int)ctx->state >= CAM_CTX_STATE_MAX) {\n"
                "\t\tmutex_unlock(&ctx->ctx_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (ctx->state_machine[ctx->state].crm_ops.get_dev_info) {",
            ),
            (
                "int cam_context_handle_crm_link(struct cam_context *ctx,\n"
                "\tstruct cam_req_mgr_core_dev_link_setup *link)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\tif (!ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!link) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Invalid link payload\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif (ctx->state_machine[ctx->state].crm_ops.link) {",
                "int cam_context_handle_crm_link(struct cam_context *ctx,\n"
                "\tstruct cam_req_mgr_core_dev_link_setup *link)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\tif (!ctx || !ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!link) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Invalid link payload\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif ((unsigned int)ctx->state >= CAM_CTX_STATE_MAX) {\n"
                "\t\tmutex_unlock(&ctx->ctx_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (ctx->state_machine[ctx->state].crm_ops.link) {",
            ),
            (
                "int cam_context_handle_crm_unlink(struct cam_context *ctx,\n"
                "\tstruct cam_req_mgr_core_dev_link_setup *unlink)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\tif (!ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!unlink) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Invalid unlink payload\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif (ctx->state_machine[ctx->state].crm_ops.unlink) {",
                "int cam_context_handle_crm_unlink(struct cam_context *ctx,\n"
                "\tstruct cam_req_mgr_core_dev_link_setup *unlink)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\tif (!ctx || !ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!unlink) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Invalid unlink payload\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif ((unsigned int)ctx->state >= CAM_CTX_STATE_MAX) {\n"
                "\t\tmutex_unlock(&ctx->ctx_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (ctx->state_machine[ctx->state].crm_ops.unlink) {",
            ),
            (
                "int cam_context_handle_crm_apply_req(struct cam_context *ctx,\n"
                "\tstruct cam_req_mgr_apply_request *apply)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\tif (!ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!apply) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Invalid apply request payload\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif (ctx->state_machine[ctx->state].crm_ops.apply_req) {",
                "int cam_context_handle_crm_apply_req(struct cam_context *ctx,\n"
                "\tstruct cam_req_mgr_apply_request *apply)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\tif (!ctx || !ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!apply) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Invalid apply request payload\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif ((unsigned int)ctx->state >= CAM_CTX_STATE_MAX) {\n"
                "\t\tmutex_unlock(&ctx->ctx_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (ctx->state_machine[ctx->state].crm_ops.apply_req) {",
            ),
            (
                "int cam_context_handle_crm_notify_frame_skip(\n"
                "\tstruct cam_context *ctx,\n"
                "\tstruct cam_req_mgr_apply_request *apply)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!apply) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Invalid apply request payload\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif (ctx->state_machine[ctx->state].crm_ops.notify_frame_skip)",
                "int cam_context_handle_crm_notify_frame_skip(\n"
                "\tstruct cam_context *ctx,\n"
                "\tstruct cam_req_mgr_apply_request *apply)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!ctx || !ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!apply) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Invalid apply request payload\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif ((unsigned int)ctx->state >= CAM_CTX_STATE_MAX) {\n"
                "\t\tmutex_unlock(&ctx->ctx_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (ctx->state_machine[ctx->state].crm_ops.notify_frame_skip)",
            ),
            (
                "int cam_context_handle_crm_flush_req(struct cam_context *ctx,\n"
                "\tstruct cam_req_mgr_flush_request *flush)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\tif (!ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif (ctx->state_machine[ctx->state].crm_ops.flush_req) {",
                "int cam_context_handle_crm_flush_req(struct cam_context *ctx,\n"
                "\tstruct cam_req_mgr_flush_request *flush)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\tif (!ctx || !ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif ((unsigned int)ctx->state >= CAM_CTX_STATE_MAX) {\n"
                "\t\tmutex_unlock(&ctx->ctx_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (ctx->state_machine[ctx->state].crm_ops.flush_req) {",
            ),
            (
                "int cam_context_handle_crm_process_evt(struct cam_context *ctx,\n"
                "\tstruct cam_req_mgr_link_evt_data *process_evt)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif (ctx->state_machine[ctx->state].crm_ops.process_evt) {",
                "int cam_context_handle_crm_process_evt(struct cam_context *ctx,\n"
                "\tstruct cam_req_mgr_link_evt_data *process_evt)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!ctx || !ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif ((unsigned int)ctx->state >= CAM_CTX_STATE_MAX) {\n"
                "\t\tmutex_unlock(&ctx->ctx_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (ctx->state_machine[ctx->state].crm_ops.process_evt) {",
            ),
            (
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\n"
                "\tif (ctx->state_machine[ctx->state].crm_ops.dump_req)",
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif ((unsigned int)ctx->state >= CAM_CTX_STATE_MAX) {\n"
                "\t\tmutex_unlock(&ctx->ctx_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (ctx->state_machine[ctx->state].crm_ops.dump_req)",
            ),
            (
                "int cam_context_dump_pf_info(struct cam_context *ctx,\n"
                "\tstruct cam_smmu_pf_info *pf_info)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!ctx->state_machine) {",
                "int cam_context_dump_pf_info(struct cam_context *ctx,\n"
                "\tstruct cam_smmu_pf_info *pf_info)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!ctx || !ctx->state_machine) {",
            ),
            (
                "int cam_context_handle_message(struct cam_context *ctx,\n"
                "\tuint32_t msg_type, uint32_t *data)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!ctx->state_machine) {",
                "int cam_context_handle_message(struct cam_context *ctx,\n"
                "\tuint32_t msg_type, uint32_t *data)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!ctx || !ctx->state_machine) {",
            ),
            (
                "int cam_context_handle_acquire_dev(struct cam_context *ctx,\n"
                "\tstruct cam_acquire_dev_cmd *cmd)\n"
                "{\n"
                "\tint rc;\n"
                "\tint i;\n"
                "\n"
                "\tif (!ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!cmd) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Invalid acquire device command payload\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif (ctx->state_machine[ctx->state].ioctl_ops.acquire_dev) {\n"
                "\t\trc = ctx->state_machine[ctx->state].ioctl_ops.acquire_dev(\n"
                "\t\t\tctx, cmd);\n"
                "\t} else {\n"
                "\t\tCAM_ERR(CAM_CORE, \"No acquire device in dev %d, state %d\",\n"
                "\t\t\tcmd->dev_handle, ctx->state);\n"
                "\t\trc = -EPROTO;\n"
                "\t}\n"
                "\n"
                "\tINIT_LIST_HEAD(&ctx->active_req_list);\n"
                "\tINIT_LIST_HEAD(&ctx->wait_req_list);\n"
                "\tINIT_LIST_HEAD(&ctx->pending_req_list);\n"
                "\tINIT_LIST_HEAD(&ctx->free_req_list);\n"
                "\n"
                "\tfor (i = 0; i < ctx->req_size; i++) {\n"
                "\t\tINIT_LIST_HEAD(&ctx->req_list[i].list);\n"
                "\t\tlist_add_tail(&ctx->req_list[i].list, &ctx->free_req_list);\n"
                "\t}\n"
                "\n"
                "\tmutex_unlock(&ctx->ctx_mutex);",
                "int cam_context_handle_acquire_dev(struct cam_context *ctx,\n"
                "\tstruct cam_acquire_dev_cmd *cmd)\n"
                "{\n"
                "\tint rc;\n"
                "\tint i;\n"
                "\n"
                "\tif (!ctx || !ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!cmd) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Invalid acquire device command payload\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif ((unsigned int)ctx->state >= CAM_CTX_STATE_MAX) {\n"
                "\t\tmutex_unlock(&ctx->ctx_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (ctx->state_machine[ctx->state].ioctl_ops.acquire_dev) {\n"
                "\t\trc = ctx->state_machine[ctx->state].ioctl_ops.acquire_dev(\n"
                "\t\t\tctx, cmd);\n"
                "\t} else {\n"
                "\t\tCAM_ERR(CAM_CORE, \"No acquire device in dev %d, state %d\",\n"
                "\t\t\tcmd->dev_handle, ctx->state);\n"
                "\t\trc = -EPROTO;\n"
                "\t}\n"
                "\n"
                "\tif (!rc) {\n"
                "\t\tINIT_LIST_HEAD(&ctx->active_req_list);\n"
                "\t\tINIT_LIST_HEAD(&ctx->wait_req_list);\n"
                "\t\tINIT_LIST_HEAD(&ctx->pending_req_list);\n"
                "\t\tINIT_LIST_HEAD(&ctx->free_req_list);\n"
                "\n"
                "\t\tfor (i = 0; i < ctx->req_size; i++) {\n"
                "\t\t\tINIT_LIST_HEAD(&ctx->req_list[i].list);\n"
                "\t\t\tlist_add_tail(&ctx->req_list[i].list, &ctx->free_req_list);\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tmutex_unlock(&ctx->ctx_mutex);",
            ),
            (
                "int cam_context_handle_acquire_hw(struct cam_context *ctx,\n"
                "\tvoid *args)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\tif (!ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!args) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Invalid acquire device hw command payload\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif (ctx->state_machine[ctx->state].ioctl_ops.acquire_hw) {",
                "int cam_context_handle_acquire_hw(struct cam_context *ctx,\n"
                "\tvoid *args)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\tif (!ctx || !ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!args) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Invalid acquire device hw command payload\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif ((unsigned int)ctx->state >= CAM_CTX_STATE_MAX) {\n"
                "\t\tmutex_unlock(&ctx->ctx_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (ctx->state_machine[ctx->state].ioctl_ops.acquire_hw) {",
            ),
            (
                "int cam_context_handle_release_dev(struct cam_context *ctx,\n"
                "\tstruct cam_release_dev_cmd *cmd)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\tif (!ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!cmd) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Invalid release device command payload\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif (ctx->state_machine[ctx->state].ioctl_ops.release_dev) {",
                "int cam_context_handle_release_dev(struct cam_context *ctx,\n"
                "\tstruct cam_release_dev_cmd *cmd)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\tif (!ctx || !ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!cmd) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Invalid release device command payload\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif ((unsigned int)ctx->state >= CAM_CTX_STATE_MAX) {\n"
                "\t\tmutex_unlock(&ctx->ctx_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (ctx->state_machine[ctx->state].ioctl_ops.release_dev) {",
            ),
            (
                "int cam_context_handle_release_hw(struct cam_context *ctx,\n"
                "\tvoid *args)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\tif (!ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!args) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Invalid release HW command payload\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif (ctx->state_machine[ctx->state].ioctl_ops.release_hw) {",
                "int cam_context_handle_release_hw(struct cam_context *ctx,\n"
                "\tvoid *args)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\tif (!ctx || !ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!args) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Invalid release HW command payload\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif ((unsigned int)ctx->state >= CAM_CTX_STATE_MAX) {\n"
                "\t\tmutex_unlock(&ctx->ctx_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (ctx->state_machine[ctx->state].ioctl_ops.release_hw) {",
            ),
            (
                "int cam_context_handle_flush_dev(struct cam_context *ctx,\n"
                "\tstruct cam_flush_dev_cmd *cmd)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!cmd) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Invalid flush device command payload\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif (ctx->state_machine[ctx->state].ioctl_ops.flush_dev) {",
                "int cam_context_handle_flush_dev(struct cam_context *ctx,\n"
                "\tstruct cam_flush_dev_cmd *cmd)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!ctx || !ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!cmd) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Invalid flush device command payload\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif ((unsigned int)ctx->state >= CAM_CTX_STATE_MAX) {\n"
                "\t\tmutex_unlock(&ctx->ctx_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (ctx->state_machine[ctx->state].ioctl_ops.flush_dev) {",
            ),
            (
                "int cam_context_handle_config_dev(struct cam_context *ctx,\n"
                "\tstruct cam_config_dev_cmd *cmd)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\tif (!ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!cmd) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Invalid config device command payload\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif (ctx->state_machine[ctx->state].ioctl_ops.config_dev) {",
                "int cam_context_handle_config_dev(struct cam_context *ctx,\n"
                "\tstruct cam_config_dev_cmd *cmd)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\tif (!ctx || !ctx->state_machine) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"context is not ready\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!cmd) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Invalid config device command payload\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif ((unsigned int)ctx->state >= CAM_CTX_STATE_MAX) {\n"
                "\t\tmutex_unlock(&ctx->ctx_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (ctx->state_machine[ctx->state].ioctl_ops.config_dev) {",
            ),
            (
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif (ctx->state_machine[ctx->state].ioctl_ops.start_dev)",
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif ((unsigned int)ctx->state >= CAM_CTX_STATE_MAX) {\n"
                "\t\tmutex_unlock(&ctx->ctx_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (ctx->state_machine[ctx->state].ioctl_ops.start_dev)",
            ),
            (
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif (ctx->state_machine[ctx->state].ioctl_ops.stop_dev)",
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif ((unsigned int)ctx->state >= CAM_CTX_STATE_MAX) {\n"
                "\t\tmutex_unlock(&ctx->ctx_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (ctx->state_machine[ctx->state].ioctl_ops.stop_dev)",
            ),
            (
                "\tif (ctx->state_machine[ctx->state].ioctl_ops.shutdown_dev)",
                "\tif ((unsigned int)ctx->state >= CAM_CTX_STATE_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (ctx->state_machine[ctx->state].ioctl_ops.shutdown_dev)",
            ),
            (
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif (ctx->state_machine[ctx->state].dumpinfo_ops)",
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif ((unsigned int)ctx->state >= CAM_CTX_STATE_MAX) {\n"
                "\t\tmutex_unlock(&ctx->ctx_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (ctx->state_machine[ctx->state].dumpinfo_ops)",
            ),
            (
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tCAM_DBG(CAM_CORE, \"dump device in dev %d, name %s state %d\",",
                "\tmutex_lock(&ctx->ctx_mutex);\n"
                "\tif ((unsigned int)ctx->state >= CAM_CTX_STATE_MAX) {\n"
                "\t\tmutex_unlock(&ctx->ctx_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tCAM_DBG(CAM_CORE, \"dump device in dev %d, name %s state %d\",",
            ),
            (
                "\t/* crm_node_intf is optinal */\n"
                "\tif (!ctx || !hw_mgr_intf || !req_list) {",
                "\t/* crm_node_intf is optinal */\n"
                "\tif (!ctx || !dev_name || !hw_mgr_intf || !req_list) {",
            ),
        ],
    )

    # =========================================================================
    # 2. techpack/camera/drivers/cam_core/cam_context_utils.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_core/cam_context_utils.c",
        "/* COS17_R10_W1A_CAM_CONTEXT_UTILS_FIX */",
        "cam_context_utils.c bounds/offset/race/leak fixes across sync, config, prepare, flush, dump",
        [
            (
                "\t\tif ((status == CAM_SYNC_STATE_SIGNALED_ERROR) ||\n"
                "\t\t\t(status == CAM_SYNC_STATE_SIGNALED_CANCEL)) {\n"
                "\t\t\tCAM_DBG(CAM_CTXT, \"fence error: %d on obj %d\",\n"
                "\t\t\t\tstatus, sync_obj);\n"
                "\t\t\tflush_cmd.req_id = req->request_id;\n"
                "\t\t\tcam_context_flush_req_to_hw(ctx, &flush_cmd);\n"
                "\t\t}",
                "\t\tif ((status == CAM_SYNC_STATE_SIGNALED_ERROR) || /* COS17_R10_W1A_CAM_CONTEXT_UTILS_FIX */\n"
                "\t\t\t(status == CAM_SYNC_STATE_SIGNALED_CANCEL)) {\n"
                "\t\t\tCAM_DBG(CAM_CTXT, \"fence error: %d on obj %d\",\n"
                "\t\t\t\tstatus, sync_obj);\n"
                "\t\t\tmemset(&flush_cmd, 0, sizeof(flush_cmd));\n"
                "\t\t\tflush_cmd.req_id = req->request_id;\n"
                "\t\t\tcam_context_flush_req_to_hw(ctx, &flush_cmd);\n"
                "\t\t}",
            ),
            (
                "\tif (!ctx->hw_mgr_intf->hw_config_stream_settings) {\n"
                "\t\tCAM_ERR(CAM_CTXT, \"[%s][%d] HW interface is not ready\",\n"
                "\t\t\tctx->dev_name, ctx->ctx_id);\n"
                "\t\trc = -EFAULT;\n"
                "\t\treturn rc;\n"
                "\t}",
                "\tif (!ctx->hw_mgr_intf ||\n"
                "\t\t!ctx->hw_mgr_intf->hw_config_stream_settings) {\n"
                "\t\tCAM_ERR(CAM_CTXT, \"[%s][%d] HW interface is not ready\",\n"
                "\t\t\tctx->dev_name, ctx->ctx_id);\n"
                "\t\trc = -EFAULT;\n"
                "\t\treturn rc;\n"
                "\t}",
            ),
            (
                "\tpacket = (struct cam_packet *) ((uint8_t *)packet_addr +\n"
                "\t\t(uint32_t)cmd->offset);\n"
                "\n"
                "\tmemset(&cfg, 0, sizeof(cfg));",
                "\tif ((len < sizeof(struct cam_packet)) ||\n"
                "\t\t((size_t)cmd->offset > (len - sizeof(struct cam_packet)))) {\n"
                "\t\tCAM_ERR(CAM_CTXT, \"invalid buff length: %zu or offset\", len);\n"
                "\t\tcam_mem_put_cpu_buf((int32_t)cmd->packet_handle);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tpacket = (struct cam_packet *) ((uint8_t *)packet_addr +\n"
                "\t\t(size_t)cmd->offset);\n"
                "\n"
                "\tmemset(&cfg, 0, sizeof(cfg));",
            ),
            (
                "\tint32_t i = 0, j = 0;\n"
                "\n"
                "\tif (!ctx || !cmd) {",
                "\tint32_t i = 0, j = 0;\n"
                "\tbool skip_free_req = false;\n"
                "\n"
                "\tif (!ctx || !cmd) {",
            ),
            (
                "\tif ((len < sizeof(struct cam_packet)) ||\n"
                "\t\t(cmd->offset >= (len - sizeof(struct cam_packet)))) {\n"
                "\t\tCAM_ERR(CAM_CTXT, \"Not enough buf\");\n"
                "\t\tcam_mem_put_cpu_buf((int32_t) cmd->packet_handle);\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t}\n"
                "\tremain_len = len;\n"
                "\tif ((len < sizeof(struct cam_packet)) ||\n"
                "\t\t((size_t)cmd->offset >= len - sizeof(struct cam_packet))) {\n"
                "\t\tCAM_ERR(CAM_CTXT, \"invalid buff length: %zu or offset\", len);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto free_req;\n"
                "\t}\n"
                "\n"
                "\tremain_len -= (size_t)cmd->offset;\n"
                "\tpacket = (struct cam_packet *) ((uint8_t *)packet_addr +\n"
                "\t\t(uint32_t)cmd->offset);",
                "\tremain_len = len;\n"
                "\tif ((len < sizeof(struct cam_packet)) ||\n"
                "\t\t((size_t)cmd->offset >= len - sizeof(struct cam_packet))) {\n"
                "\t\tCAM_ERR(CAM_CTXT, \"invalid buff length: %zu or offset\", len);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto free_req;\n"
                "\t}\n"
                "\n"
                "\tremain_len -= (size_t)cmd->offset;\n"
                "\tpacket = (struct cam_packet *) ((uint8_t *)packet_addr +\n"
                "\t\t(size_t)cmd->offset);",
            ),
            (
                "\trc = ctx->hw_mgr_intf->hw_prepare_update(\n"
                "\t\tctx->hw_mgr_intf->hw_mgr_priv, &cfg);\n"
                "\tif (rc != 0) {\n"
                "\t\tCAM_ERR(CAM_CTXT,\n"
                "\t\t\t\"[%s][%d] Prepare config packet failed in HW layer\",\n"
                "\t\t\tctx->dev_name, ctx->ctx_id);\n"
                "\t\trc = -EFAULT;\n"
                "\t\tgoto free_req;\n"
                "\t}\n"
                "\treq->num_hw_update_entries = cfg.num_hw_update_entries;",
                "\tif (!ctx->hw_mgr_intf->hw_prepare_update) {\n"
                "\t\tCAM_ERR(CAM_CTXT, \"[%s][%d] hw_prepare_update is NULL\",\n"
                "\t\t\tctx->dev_name, ctx->ctx_id);\n"
                "\t\trc = -EFAULT;\n"
                "\t\tgoto free_req;\n"
                "\t}\n"
                "\trc = ctx->hw_mgr_intf->hw_prepare_update(\n"
                "\t\tctx->hw_mgr_intf->hw_mgr_priv, &cfg);\n"
                "\tif (rc != 0) {\n"
                "\t\tCAM_ERR(CAM_CTXT,\n"
                "\t\t\t\"[%s][%d] Prepare config packet failed in HW layer\",\n"
                "\t\t\tctx->dev_name, ctx->ctx_id);\n"
                "\t\trc = -EFAULT;\n"
                "\t\tgoto free_req;\n"
                "\t}\n"
                "\tif (cfg.num_hw_update_entries > CAM_CTX_CFG_MAX ||\n"
                "\t\tcfg.num_out_map_entries > CAM_CTX_CFG_MAX ||\n"
                "\t\tcfg.num_in_map_entries > CAM_CTX_CFG_MAX) {\n"
                "\t\tCAM_ERR(CAM_CTXT, \"[%s][%d] Invalid prepare entry counts\",\n"
                "\t\t\tctx->dev_name, ctx->ctx_id);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto free_req;\n"
                "\t}\n"
                "\treq->num_hw_update_entries = cfg.num_hw_update_entries;",
            ),
            (
                "\t\t\t\tcam_context_putref(ctx);\n"
                "\t\t\t\tgoto put_ref;\n"
                "\t\t\t}\n"
                "\t\t\tCAM_DBG(CAM_CTXT, \"register in fence cb: %d ret = %d\",\n"
                "\t\t\t\treq->in_map_entries[j].sync_id, rc);\n"
                "\t\t}\n"
                "\t}\n"
                "\tcam_mem_put_cpu_buf((int32_t) cmd->packet_handle);\n"
                "\treturn rc;\n"
                "put_ref:\n"
                "\tfor (--i; i >= 0; i--) {\n"
                "\t\tif (cam_sync_put_obj_ref(req->out_map_entries[i].sync_id))\n"
                "\t\t\tCAM_ERR(CAM_CTXT, \"Failed to put ref of fence %d\",\n"
                "\t\t\t\treq->out_map_entries[i].sync_id);\n"
                "\t}\n"
                "free_req:\n"
                "\tspin_lock(&ctx->lock);\n"
                "\tlist_add_tail(&req->list, &ctx->free_req_list);\n"
                "\treq->ctx = NULL;\n"
                "\tspin_unlock(&ctx->lock);",
                "\t\t\t\tcam_context_putref(ctx);\n"
                "\t\t\t\tif (j > 0) {\n"
                "\t\t\t\t\tint32_t k, unfired = 0;\n"
                "\n"
                "\t\t\t\t\tmutex_lock(&ctx->sync_mutex);\n"
                "\t\t\t\t\treq->flushed = 1;\n"
                "\t\t\t\t\tfor (k = 0; k < j; k++) {\n"
                "\t\t\t\t\t\tif (!cam_sync_deregister_callback(\n"
                "\t\t\t\t\t\t\tcam_context_sync_callback,\n"
                "\t\t\t\t\t\t\t(void *)req,\n"
                "\t\t\t\t\t\t\treq->in_map_entries[k].sync_id)) {\n"
                "\t\t\t\t\t\t\tcam_context_putref(ctx);\n"
                "\t\t\t\t\t\t\tunfired++;\n"
                "\t\t\t\t\t\t}\n"
                "\t\t\t\t\t}\n"
                "\t\t\t\t\tif (unfired != j &&\n"
                "\t\t\t\t\t\tatomic_add_return(unfired +\n"
                "\t\t\t\t\t\t(req->num_in_map_entries - j),\n"
                "\t\t\t\t\t\t&req->num_in_acked) !=\n"
                "\t\t\t\t\t\treq->num_in_map_entries)\n"
                "\t\t\t\t\t\tskip_free_req = true;\n"
                "\t\t\t\t\telse\n"
                "\t\t\t\t\t\treq->flushed = 0;\n"
                "\t\t\t\t\tmutex_unlock(&ctx->sync_mutex);\n"
                "\t\t\t\t}\n"
                "\t\t\t\tgoto put_ref;\n"
                "\t\t\t}\n"
                "\t\t\tCAM_DBG(CAM_CTXT, \"register in fence cb: %d ret = %d\",\n"
                "\t\t\t\treq->in_map_entries[j].sync_id, rc);\n"
                "\t\t}\n"
                "\t}\n"
                "\tcam_mem_put_cpu_buf((int32_t) cmd->packet_handle);\n"
                "\treturn rc;\n"
                "put_ref:\n"
                "\tfor (--i; i >= 0; i--) {\n"
                "\t\tif (cam_sync_put_obj_ref(req->out_map_entries[i].sync_id))\n"
                "\t\t\tCAM_ERR(CAM_CTXT, \"Failed to put ref of fence %d\",\n"
                "\t\t\t\treq->out_map_entries[i].sync_id);\n"
                "\t}\n"
                "free_req:\n"
                "\tif (!skip_free_req) {\n"
                "\t\tspin_lock(&ctx->lock);\n"
                "\t\tlist_add_tail(&req->list, &ctx->free_req_list);\n"
                "\t\treq->ctx = NULL;\n"
                "\t\tspin_unlock(&ctx->lock);\n"
                "\t}",
            ),
            (
                "\t/* call HW manager to reserve the resource */\n"
                "\trc = ctx->hw_mgr_intf->hw_acquire(ctx->hw_mgr_intf->hw_mgr_priv,\n"
                "\t\t&param);",
                "\tif (!ctx->hw_mgr_intf->hw_acquire) {\n"
                "\t\tCAM_ERR(CAM_CTXT, \"[%s][%d] hw_acquire is NULL\",\n"
                "\t\t\tctx->dev_name, ctx->ctx_id);\n"
                "\t\trc = -EFAULT;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\t/* call HW manager to reserve the resource */\n"
                "\trc = ctx->hw_mgr_intf->hw_acquire(ctx->hw_mgr_intf->hw_mgr_priv,\n"
                "\t\t&param);",
            ),
            (
                "free_hw:\n"
                "\trelease.ctxt_to_hw_map = ctx->ctxt_to_hw_map;\n"
                "\tctx->hw_mgr_intf->hw_release(ctx->hw_mgr_intf->hw_mgr_priv, &release);\n"
                "\tctx->ctxt_to_hw_map = NULL;\n"
                "\tctx->dev_hdl = -1;",
                "free_hw:\n"
                "\tmemset(&release, 0, sizeof(release));\n"
                "\trelease.ctxt_to_hw_map = ctx->ctxt_to_hw_map;\n"
                "\tif (ctx->hw_mgr_intf->hw_release)\n"
                "\t\tctx->hw_mgr_intf->hw_release(ctx->hw_mgr_intf->hw_mgr_priv, &release);\n"
                "\tctx->ctxt_to_hw_map = NULL;\n"
                "\tctx->dev_hdl = -1;",
            ),
            (
                "int32_t cam_context_flush_ctx_to_hw(struct cam_context *ctx)\n"
                "{\n"
                "\tstruct cam_hw_flush_args flush_args;\n"
                "\tstruct list_head temp_list;\n"
                "\tstruct cam_ctx_request *req;\n"
                "\tuint32_t i;\n"
                "\tint rc = 0;\n"
                "\tbool free_req;\n"
                "\n"
                "\tCAM_DBG(CAM_CTXT, \"[%s] E: NRT flush ctx\", ctx->dev_name);",
                "int32_t cam_context_flush_ctx_to_hw(struct cam_context *ctx)\n"
                "{\n"
                "\tstruct cam_hw_flush_args flush_args;\n"
                "\tstruct list_head temp_list;\n"
                "\tstruct cam_ctx_request *req;\n"
                "\tuint32_t i;\n"
                "\tint rc = 0;\n"
                "\tbool free_req;\n"
                "\n"
                "\tif (!ctx || !ctx->hw_mgr_intf)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tCAM_DBG(CAM_CTXT, \"[%s] E: NRT flush ctx\", ctx->dev_name);",
            ),
            (
                "\t\treq->flushed = 1;\n"
                "\n"
                "\t\tflush_args.flush_req_pending[flush_args.num_req_pending++] =\n"
                "\t\t\treq->req_priv;\n"
                "\n"
                "\t\tfree_req = false;",
                "\t\treq->flushed = 1;\n"
                "\n"
                "\t\tif (flush_args.num_req_pending < ARRAY_SIZE(flush_args.flush_req_pending))\n"
                "\t\t\tflush_args.flush_req_pending[flush_args.num_req_pending++] =\n"
                "\t\t\t\treq->req_priv;\n"
                "\n"
                "\t\tfree_req = false;",
            ),
            (
                "\t\tlist_for_each_entry(req, &ctx->active_req_list, list) {\n"
                "\t\t\tflush_args.flush_req_active[flush_args.num_req_active++]\n"
                "\t\t\t\t= req->req_priv;\n"
                "\t\t}",
                "\t\tlist_for_each_entry(req, &ctx->active_req_list, list) {\n"
                "\t\t\tif (flush_args.num_req_active >= ARRAY_SIZE(flush_args.flush_req_active))\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tflush_args.flush_req_active[flush_args.num_req_active++]\n"
                "\t\t\t\t= req->req_priv;\n"
                "\t\t}",
            ),
            (
                "\t\t\t\t\tCAM_ERR(CAM_CTXT,\n"
                "\t\t\t\t\t\t\"Req: %llu already signalled ctx: %pK dev_name: %s dev_handle: %d ctx_state: %d\",\n"
                "\t\t\t\t\t\treq->request_id, req->ctx,\n"
                "\t\t\t\t\t\treq->ctx->dev_name,\n"
                "\t\t\t\t\t\treq->ctx->dev_hdl,\n"
                "\t\t\t\t\t\treq->ctx->state);",
                "\t\t\t\t\tCAM_ERR(CAM_CTXT,\n"
                "\t\t\t\t\t\t\"Req: %llu already signalled ctx: %pK dev_name: %s dev_handle: %d ctx_state: %d\",\n"
                "\t\t\t\t\t\treq->request_id, ctx,\n"
                "\t\t\t\t\t\tctx->dev_name,\n"
                "\t\t\t\t\t\tctx->dev_hdl,\n"
                "\t\t\t\t\t\tctx->state);",
            ),
            (
                "\t\tspin_lock(&ctx->lock);\n"
                "\t\tlist_add_tail(&req->list, &ctx->free_req_list);\n"
                "\t\tspin_unlock(&ctx->lock);\n"
                "\t\treq->ctx = NULL;",
                "\t\treq->ctx = NULL;\n"
                "\t\tspin_lock(&ctx->lock);\n"
                "\t\tlist_add_tail(&req->list, &ctx->free_req_list);\n"
                "\t\tspin_unlock(&ctx->lock);",
            ),
            (
                "\tbool free_req = false;\n"
                "\n"
                "\tCAM_DBG(CAM_CTXT, \"[%s] E: NRT flush req\", ctx->dev_name);",
                "\tbool free_req = false;\n"
                "\n"
                "\tif (!ctx || !cmd || !ctx->hw_mgr_intf)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tCAM_DBG(CAM_CTXT, \"[%s] E: NRT flush req\", ctx->dev_name);",
            ),
            (
                "\tuint32_t                        min_len;\n"
                "\tuintptr_t                       cpu_addr;\n"
                "\tstruct cam_ctx_request         *req;\n"
                "\tstruct cam_context_dump_header *hdr;\n"
                "\n"
                "\tif (!ctx || !dump_args) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Invalid parameters %pK %pK\",\n"
                "\t\t\tctx, dump_args);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tspin_lock_bh(&ctx->lock);\n"
                "\tif (list_empty(&ctx->active_req_list)) {\n"
                "\t\tCAM_ERR(CAM_CTXT, \"[%s][%d] no active request\",\n"
                "\t\t\tctx->dev_name, ctx->ctx_id);\n"
                "\t\tspin_unlock_bh(&ctx->lock);\n"
                "\t\treturn -EIO;\n"
                "\t}\n"
                "\treq = list_first_entry(&ctx->active_req_list,\n"
                "\t\tstruct cam_ctx_request, list);\n"
                "\tspin_unlock_bh(&ctx->lock);\n"
                "\trc  = cam_mem_get_cpu_buf(dump_args->buf_handle,\n"
                "\t\t&cpu_addr, &buf_len);\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_CTXT, \"Invalid hdl %u rc %d\",\n"
                "\t\t\tdump_args->buf_handle, rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\tif (dump_args->offset >= buf_len) {\n"
                "\t\tCAM_WARN(CAM_CTXT, \"dump buffer overshoot offset %zu len %zu\",\n"
                "\t\t\tdump_args->offset, buf_len);\n"
                "\t\tcam_mem_put_cpu_buf(dump_args->buf_handle);\n"
                "\t\treturn -ENOSPC;\n"
                "\t}\n"
                "\n"
                "\tremain_len = buf_len - dump_args->offset;\n"
                "\tmin_len =  sizeof(struct cam_context_dump_header) +\n"
                "\t\t    (CAM_CTXT_DUMP_NUM_WORDS + req->num_in_map_entries +\n"
                "\t\t    (req->num_out_map_entries * 2)) * sizeof(uint64_t);\n"
                "\n"
                "\tif (remain_len < min_len) {\n"
                "\t\tCAM_WARN(CAM_CTXT, \"dump buffer exhaust remain %zu min %u\",\n"
                "\t\t\tremain_len, min_len);\n"
                "\t\tcam_mem_put_cpu_buf(dump_args->buf_handle);\n"
                "\t\treturn -ENOSPC;\n"
                "\t}\n"
                "\tdst = (uint8_t *)cpu_addr + dump_args->offset;\n"
                "\thdr = (struct cam_context_dump_header *)dst;\n"
                "\tscnprintf(hdr->tag, CAM_CTXT_DUMP_TAG_MAX_LEN,\n"
                "\t\t\"%s_CTXT_DUMP:\", ctx->dev_name);\n"
                "\thdr->word_size = sizeof(uint64_t);\n"
                "\taddr = (uint64_t *)(dst + sizeof(struct cam_context_dump_header));\n"
                "\tstart = addr;\n"
                "\t*addr++ = ctx->ctx_id;\n"
                "\t*addr++ = refcount_read(&(ctx->refcount.refcount));\n"
                "\t*addr++ = ctx->last_flush_req;\n"
                "\t*addr++ = ctx->state;\n"
                "\t*addr++ = req->num_out_map_entries;\n"
                "\tfor (i = 0; i < req->num_out_map_entries; i++) {\n"
                "\t\t*addr++ = req->out_map_entries[i].resource_handle;\n"
                "\t\t*addr++ = req->out_map_entries[i].sync_id;\n"
                "\t}\n"
                "\t*addr++ = req->num_in_map_entries;\n"
                "\tfor (i = 0; i < req->num_in_map_entries; i++)\n"
                "\t\t*addr++ = req->in_map_entries[i].sync_id;\n"
                "\thdr->size = hdr->word_size * (addr - start);\n"
                "\tdump_args->offset += hdr->size +\n"
                "\t\tsizeof(struct cam_context_dump_header);\n"
                "\tcam_mem_put_cpu_buf(dump_args->buf_handle);\n"
                "\treturn 0;",
                "\tsize_t                          min_len;\n"
                "\tuintptr_t                       cpu_addr;\n"
                "\tstruct cam_ctx_request         *req;\n"
                "\tstruct cam_context_dump_header *hdr;\n"
                "\n"
                "\tif (!ctx || !dump_args) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Invalid parameters %pK %pK\",\n"
                "\t\t\tctx, dump_args);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trc  = cam_mem_get_cpu_buf(dump_args->buf_handle,\n"
                "\t\t&cpu_addr, &buf_len);\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_CTXT, \"Invalid hdl %u rc %d\",\n"
                "\t\t\tdump_args->buf_handle, rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\tif (dump_args->offset >= buf_len) {\n"
                "\t\tCAM_WARN(CAM_CTXT, \"dump buffer overshoot offset %zu len %zu\",\n"
                "\t\t\tdump_args->offset, buf_len);\n"
                "\t\tcam_mem_put_cpu_buf(dump_args->buf_handle);\n"
                "\t\treturn -ENOSPC;\n"
                "\t}\n"
                "\n"
                "\tspin_lock_bh(&ctx->lock);\n"
                "\tif (list_empty(&ctx->active_req_list)) {\n"
                "\t\tCAM_ERR(CAM_CTXT, \"[%s][%d] no active request\",\n"
                "\t\t\tctx->dev_name, ctx->ctx_id);\n"
                "\t\tspin_unlock_bh(&ctx->lock);\n"
                "\t\tcam_mem_put_cpu_buf(dump_args->buf_handle);\n"
                "\t\treturn -EIO;\n"
                "\t}\n"
                "\treq = list_first_entry(&ctx->active_req_list,\n"
                "\t\tstruct cam_ctx_request, list);\n"
                "\tif (req->num_in_map_entries > CAM_CTX_CFG_MAX ||\n"
                "\t\treq->num_out_map_entries > CAM_CTX_CFG_MAX) {\n"
                "\t\tspin_unlock_bh(&ctx->lock);\n"
                "\t\tcam_mem_put_cpu_buf(dump_args->buf_handle);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tremain_len = buf_len - dump_args->offset;\n"
                "\tmin_len = sizeof(struct cam_context_dump_header) +\n"
                "\t\t((size_t)CAM_CTXT_DUMP_NUM_WORDS +\n"
                "\t\t(size_t)req->num_in_map_entries +\n"
                "\t\t((size_t)req->num_out_map_entries * 2)) * sizeof(uint64_t);\n"
                "\n"
                "\tif (remain_len < min_len) {\n"
                "\t\tCAM_WARN(CAM_CTXT, \"dump buffer exhaust remain %zu min %zu\",\n"
                "\t\t\tremain_len, min_len);\n"
                "\t\tspin_unlock_bh(&ctx->lock);\n"
                "\t\tcam_mem_put_cpu_buf(dump_args->buf_handle);\n"
                "\t\treturn -ENOSPC;\n"
                "\t}\n"
                "\tdst = (uint8_t *)cpu_addr + dump_args->offset;\n"
                "\thdr = (struct cam_context_dump_header *)dst;\n"
                "\tscnprintf(hdr->tag, CAM_CTXT_DUMP_TAG_MAX_LEN,\n"
                "\t\t\"%s_CTXT_DUMP:\", ctx->dev_name);\n"
                "\thdr->word_size = sizeof(uint64_t);\n"
                "\taddr = (uint64_t *)(dst + sizeof(struct cam_context_dump_header));\n"
                "\tstart = addr;\n"
                "\t*addr++ = ctx->ctx_id;\n"
                "\t*addr++ = refcount_read(&(ctx->refcount.refcount));\n"
                "\t*addr++ = ctx->last_flush_req;\n"
                "\t*addr++ = ctx->state;\n"
                "\t*addr++ = req->num_out_map_entries;\n"
                "\tfor (i = 0; i < req->num_out_map_entries; i++) {\n"
                "\t\t*addr++ = req->out_map_entries[i].resource_handle;\n"
                "\t\t*addr++ = req->out_map_entries[i].sync_id;\n"
                "\t}\n"
                "\t*addr++ = req->num_in_map_entries;\n"
                "\tfor (i = 0; i < req->num_in_map_entries; i++)\n"
                "\t\t*addr++ = req->in_map_entries[i].sync_id;\n"
                "\thdr->size = hdr->word_size * (addr - start);\n"
                "\tdump_args->offset += hdr->size +\n"
                "\t\tsizeof(struct cam_context_dump_header);\n"
                "\tspin_unlock_bh(&ctx->lock);\n"
                "\tcam_mem_put_cpu_buf(dump_args->buf_handle);\n"
                "\treturn 0;",
            ),
        ],
    )

    # =========================================================================
    # 3. techpack/camera/drivers/cam_core/cam_node.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_core/cam_node.c",
        "/* COS17_R10_W1A_CAM_NODE_FIX */",
        "cam_node.c dev_name checks, shutdown bounds, release error preservation, u64_to_user_ptr, acquire rollback",
        [
            (
                "\tctx = (struct cam_context *)cam_get_device_priv(acquire->dev_handle);\n"
                "\tif (!ctx) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Can not get context for handle %d\",\n"
                "\t\t\tacquire->dev_handle);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trc = cam_context_handle_acquire_hw(ctx, acquire);",
                "\tctx = (struct cam_context *)cam_get_device_priv(acquire->dev_handle); /* COS17_R10_W1A_CAM_NODE_FIX */\n"
                "\tif (!ctx) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"Can not get context for handle %d\",\n"
                "\t\t\tacquire->dev_handle);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (strcmp(node->name, ctx->dev_name)) {\n"
                "\t\tCAM_ERR(CAM_CORE, \"node name %s dev name:%s not matching\",\n"
                "\t\t\tnode->name, ctx->dev_name);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trc = cam_context_handle_acquire_hw(ctx, acquire);",
            ),
            (
                "\tint rc = 0, ret = 0;\n"
                "\n"
                "\twhile ((dev_index = cam_get_dev_handle_info(cmd->handle,\n"
                "\t\t&ctx, dev_index)) < CAM_REQ_MGR_MAX_HANDLES_V2) {\n"
                "\t\tret = cam_context_handle_shutdown_dev(ctx, cmd, fh);",
                "\tint rc = 0, ret = 0;\n"
                "\n"
                "\tif (!node || !cmd)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\twhile ((dev_index = cam_get_dev_handle_info(cmd->handle,\n"
                "\t\t&ctx, dev_index)) >= 0 &&\n"
                "\t\tdev_index < CAM_REQ_MGR_MAX_HANDLES_V2) {\n"
                "\t\tif (!ctx)\n"
                "\t\t\tcontinue;\n"
                "\t\tret = cam_context_handle_shutdown_dev(ctx, cmd, fh);",
            ),
            (
                "static int __cam_node_handle_release_dev(struct cam_node *node,\n"
                "\tstruct cam_release_dev_cmd *release)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct cam_context *ctx = NULL;\n"
                "\n"
                "\tif (!release)",
                "static int __cam_node_handle_release_dev(struct cam_node *node,\n"
                "\tstruct cam_release_dev_cmd *release)\n"
                "{\n"
                "\tint rc = 0, destroy_rc;\n"
                "\tstruct cam_context *ctx = NULL;\n"
                "\n"
                "\tif (!release)",
            ),
            (
                "\t} else {\n"
                "\t\tCAM_WARN(CAM_CORE,\n"
                "\t\t\t\"node %s context id %u state %d invalid to release hdl\",\n"
                "\t\t\tnode->name, ctx->ctx_id, ctx->state);\n"
                "\t\tgoto destroy_dev_hdl;\n"
                "\t}\n"
                "\n"
                "\tcam_context_putref(ctx);\n"
                "\n"
                "destroy_dev_hdl:\n"
                "\trc = cam_destroy_device_hdl(release->dev_handle);\n"
                "\tif (rc)\n"
                "\t\tCAM_ERR(CAM_CORE, \"destroy device hdl failed for node %s\",\n"
                "\t\t\tnode->name);\n"
                "\telse\n"
                "\t\tctx->dev_hdl = -1;",
                "\t} else {\n"
                "\t\tCAM_WARN(CAM_CORE,\n"
                "\t\t\t\"node %s context id %u state %d invalid to release hdl\",\n"
                "\t\t\tnode->name, ctx->ctx_id, ctx->state);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto destroy_dev_hdl;\n"
                "\t}\n"
                "\n"
                "\tcam_context_putref(ctx);\n"
                "\n"
                "destroy_dev_hdl:\n"
                "\tdestroy_rc = cam_destroy_device_hdl(release->dev_handle);\n"
                "\tif (destroy_rc)\n"
                "\t\tCAM_ERR(CAM_CORE, \"destroy device hdl failed for node %s\",\n"
                "\t\t\tnode->name);\n"
                "\telse\n"
                "\t\tctx->dev_hdl = -1;\n"
                "\tif (!rc)\n"
                "\t\trc = destroy_rc;",
            ),
            (
                "\tctx = (struct cam_context *)cam_get_device_priv(dump->dev_handle);\n"
                "\tif (!ctx) {\n"
                "\t\tCAM_ERR_RATE_LIMIT(CAM_CORE,\n"
                "\t\t\t\"Can not get context for handle %d\",\n"
                "\t\t\tdump->dev_handle);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trc = cam_context_handle_dump_dev(ctx, dump);",
                "\tctx = (struct cam_context *)cam_get_device_priv(dump->dev_handle);\n"
                "\tif (!ctx) {\n"
                "\t\tCAM_ERR_RATE_LIMIT(CAM_CORE,\n"
                "\t\t\t\"Can not get context for handle %d\",\n"
                "\t\t\tdump->dev_handle);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (strcmp(node->name, ctx->dev_name)) {\n"
                "\t\tCAM_ERR_RATE_LIMIT(CAM_CORE,\n"
                "\t\t\t\"node name %s dev name:%s not matching\",\n"
                "\t\t\tnode->name, ctx->dev_name);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trc = cam_context_handle_dump_dev(ctx, dump);",
            ),
            (
                "int cam_node_shutdown(struct cam_node *node)\n"
                "{\n"
                "\tint i = 0;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!node)\n"
                "\t\treturn -EINVAL;",
                "int cam_node_shutdown(struct cam_node *node)\n"
                "{\n"
                "\tint i = 0;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!node || (node->ctx_size && !node->ctx_list))\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\tif (!node || !hw_mgr_intf ||\n"
                "\t\tsizeof(node->hw_mgr_intf) != sizeof(*hw_mgr_intf)) {",
                "\tif (!node || !name || !hw_mgr_intf ||\n"
                "\t\t(ctx_size && !ctx_list) ||\n"
                "\t\tsizeof(node->hw_mgr_intf) != sizeof(*hw_mgr_intf)) {",
            ),
            (
                "int cam_node_handle_ioctl(struct cam_node *node, struct cam_control *cmd)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!cmd)\n"
                "\t\treturn -EINVAL;",
                "int cam_node_handle_ioctl(struct cam_node *node, struct cam_control *cmd)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!node || !cmd)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\t\tif (copy_to_user(u64_to_user_ptr(cmd->handle), &acquire,\n"
                "\t\t\tsizeof(acquire)))\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\tbreak;",
                "\t\tif (copy_to_user(u64_to_user_ptr(cmd->handle), &acquire,\n"
                "\t\t\tsizeof(acquire))) {\n"
                "\t\t\tstruct cam_release_dev_cmd release;\n"
                "\n"
                "\t\t\tmemset(&release, 0, sizeof(release));\n"
                "\t\t\trelease.session_handle = acquire.session_handle;\n"
                "\t\t\trelease.dev_handle = acquire.dev_handle;\n"
                "\t\t\t__cam_node_handle_release_dev(node, &release);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\tbreak;",
            ),
            (
                "\t\tif (copy_from_user(&api_version, (void __user *)cmd->handle,\n"
                "\t\t\tsizeof(api_version))) {\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (api_version == 1) {\n"
                "\t\t\tacquire_size = sizeof(struct cam_acquire_hw_cmd_v1);",
                "\t\tif (copy_from_user(&api_version, u64_to_user_ptr(cmd->handle),\n"
                "\t\t\tsizeof(api_version))) {\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (api_version == 1) {\n"
                "\t\t\tacquire_size = sizeof(struct cam_acquire_hw_cmd_v1);",
            ),
            (
                "\t\tif (copy_from_user(acquire_ptr, (void __user *)cmd->handle,\n"
                "\t\t\tacquire_size)) {",
                "\t\tif (copy_from_user(acquire_ptr, u64_to_user_ptr(cmd->handle),\n"
                "\t\t\tacquire_size)) {",
            ),
            (
                "\t\tif (copy_to_user((void __user *)cmd->handle, acquire_ptr,\n"
                "\t\t\tacquire_size))",
                "\t\tif (copy_to_user(u64_to_user_ptr(cmd->handle), acquire_ptr,\n"
                "\t\t\tacquire_size))",
            ),
            (
                "\t\tif (copy_from_user(&api_version, (void __user *)cmd->handle,\n"
                "\t\t\tsizeof(api_version))) {\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (api_version == 1) {\n"
                "\t\t\trelease_size = sizeof(struct cam_release_hw_cmd_v1);",
                "\t\tif (copy_from_user(&api_version, u64_to_user_ptr(cmd->handle),\n"
                "\t\t\tsizeof(api_version))) {\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (api_version == 1) {\n"
                "\t\t\trelease_size = sizeof(struct cam_release_hw_cmd_v1);",
            ),
            (
                "\t\tif (copy_from_user(release_ptr, (void __user *)cmd->handle,\n"
                "\t\t\trelease_size)) {",
                "\t\tif (copy_from_user(release_ptr, u64_to_user_ptr(cmd->handle),\n"
                "\t\t\trelease_size)) {",
            ),
        ],
    )

    # =========================================================================
    # 4. techpack/camera/drivers/cam_core/cam_subdev.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_core/cam_subdev.c",
        "/* COS17_R10_W1A_CAM_SUBDEV_FIX */",
        "cam_subdev.c NULL arg check, compat cmd restriction, and sd->token NULL clear",
        [
            (
                "\tcase VIDIOC_CAM_CONTROL:\n"
                "\t\tcam_req_mgr_rwsem_read_op(CAM_SUBDEV_LOCK);",
                "\tcase VIDIOC_CAM_CONTROL: /* COS17_R10_W1A_CAM_SUBDEV_FIX */\n"
                "\t\tif (!arg) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\tcam_req_mgr_rwsem_read_op(CAM_SUBDEV_LOCK);",
            ),
            (
                "\tstruct cam_control cmd_data;\n"
                "\tint rc;\n"
                "\n"
                "\tif (copy_from_user(&cmd_data, (void __user *)arg,",
                "\tstruct cam_control cmd_data;\n"
                "\tint rc;\n"
                "\n"
                "\tif (cmd != VIDIOC_CAM_CONTROL)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (copy_from_user(&cmd_data, (void __user *)arg,",
            ),
            (
                "\tcam_node_deinit((struct cam_node *)sd->token);\n"
                "\tkfree(sd->token);",
                "\tcam_node_deinit((struct cam_node *)sd->token);\n"
                "\tkfree(sd->token);\n"
                "\tsd->token = NULL;",
            ),
            (
                "err:\n"
                "\tkfree(node);\n"
                "\treturn rc;",
                "err:\n"
                "\tsd->token = NULL;\n"
                "\tkfree(node);\n"
                "\treturn rc;",
            ),
        ],
    )

    # =========================================================================
    # 5. techpack/camera/drivers/cam_req_mgr/cam_mem_mgr.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_req_mgr/cam_mem_mgr.c",
        "/* COS17_R10_W1A_CAM_MEM_MGR_FIX */",
        "cam_mem_mgr.c refcount underflow/UAF guards, AB-BA lock order fix, debugfs IS_ERR_OR_NULL, partial unmap",
        [
            (
                "\tdbgfileptr = debugfs_create_dir(\"camera_memmgr\", NULL);\n"
                "\tif (!dbgfileptr) {\n"
                "\t\tCAM_ERR(CAM_MEM,\"DebugFS could not create directory!\");\n"
                "\t\trc = -ENOENT;\n"
                "\t\tgoto end;\n"
                "\t}",
                "\tdbgfileptr = debugfs_create_dir(\"camera_memmgr\", NULL); /* COS17_R10_W1A_CAM_MEM_MGR_FIX */\n"
                "\tif (IS_ERR_OR_NULL(dbgfileptr)) {\n"
                "\t\tif (IS_ERR(dbgfileptr) && PTR_ERR(dbgfileptr) == -ENODEV) {\n"
                "\t\t\tCAM_WARN(CAM_MEM, \"DebugFS not enabled in kernel!\");\n"
                "\t\t} else {\n"
                "\t\t\tCAM_ERR(CAM_MEM, \"DebugFS could not create directory!\");\n"
                "\t\t\trc = dbgfileptr ? PTR_ERR(dbgfileptr) : -ENOENT;\n"
                "\t\t}\n"
                "\t\tgoto end;\n"
                "\t}",
            ),
            (
                "int cam_mem_mgr_init(void)\n"
                "{\n"
                "\tint i;\n"
                "\tint bitmap_size;\n"
                "\n"
                "\tmemset(tbl.bufq, 0, sizeof(tbl.bufq));",
                "int cam_mem_mgr_init(void)\n"
                "{\n"
                "\tint i;\n"
                "\tint bitmap_size;\n"
                "\n"
                "\tif (atomic_read(&cam_mem_mgr_state) == CAM_MEM_MGR_INITIALIZED)\n"
                "\t\treturn -EALREADY;\n"
                "\n"
                "\tmemset(tbl.bufq, 0, sizeof(tbl.bufq));",
            ),
            (
                "\ttbl.bufq[idx].fd = -1;\n"
                "\ttbl.bufq[idx].buf_handle = -1;\n"
                "\tmemset(&tbl.bufq[idx].timestamp, 0, sizeof(struct timespec64));",
                "\ttbl.bufq[idx].dma_buf = NULL;\n"
                "\ttbl.bufq[idx].flags = 0;\n"
                "\ttbl.bufq[idx].kmdvaddr = 0;\n"
                "\ttbl.bufq[idx].vaddr = 0;\n"
                "\ttbl.bufq[idx].len = 0;\n"
                "\ttbl.bufq[idx].num_hdl = 0;\n"
                "\tmemset(tbl.bufq[idx].hdls, 0, sizeof(tbl.bufq[idx].hdls));\n"
                "\ttbl.bufq[idx].fd = -1;\n"
                "\ttbl.bufq[idx].buf_handle = -1;\n"
                "\tmemset(&tbl.bufq[idx].timestamp, 0, sizeof(struct timespec64));",
            ),
            (
                "\tint rc = 0, idx;\n"
                "\n"
                "\t*len_ptr = 0;",
                "\tint rc = 0, idx;\n"
                "\n"
                "\tif (!iova_ptr || !len_ptr)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t*len_ptr = 0;",
            ),
            (
                "\tif (cmd->buf_handle != tbl.bufq[idx].buf_handle) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\trc = dma_buf_get_flags(tbl.bufq[idx].dma_buf, &dmabuf_flag);",
                "\tif (cmd->buf_handle != tbl.bufq[idx].buf_handle ||\n"
                "\t\t!tbl.bufq[idx].dma_buf) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\trc = dma_buf_get_flags(tbl.bufq[idx].dma_buf, &dmabuf_flag);",
            ),
            (
                "static int cam_mem_util_check_alloc_flags(struct cam_mem_mgr_alloc_cmd *cmd)\n"
                "{\n"
                "\tif (cmd->num_hdl > CAM_MEM_MMU_MAX_HANDLE) {",
                "static int cam_mem_util_check_alloc_flags(struct cam_mem_mgr_alloc_cmd *cmd)\n"
                "{\n"
                "\tif (!cmd->len) {\n"
                "\t\tCAM_ERR(CAM_MEM, \"Invalid zero alloc length\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (cmd->num_hdl > CAM_MEM_MMU_MAX_HANDLE) {",
            ),
            (
                "\tint i;\n"
                "\tint rc = -1;\n"
                "\tint dir = cam_mem_util_get_dma_dir(flags);\n"
                "\tbool dis_delayed_unmap = false;\n"
                "\n"
                "\tif (dir < 0) {",
                "\tint i;\n"
                "\tint rc = -EINVAL;\n"
                "\tint dir = cam_mem_util_get_dma_dir(flags);\n"
                "\tbool dis_delayed_unmap = false;\n"
                "\n"
                "\tif (num_hdls <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (dir < 0) {",
            ),
            (
                "\tmutex_lock(&tbl.m_lock);\n"
                "\tfor_each_set_bit(i, tbl.bitmap, tbl.bits) {\n"
                "\t\tif (tbl.bufq[i].fd == fd) {\n"
                "\t\t\tis_internal = tbl.bufq[i].is_internal;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&tbl.m_lock);",
                "\tmutex_lock(&tbl.m_lock);\n"
                "\tif (tbl.bitmap) {\n"
                "\t\tfor_each_set_bit(i, tbl.bitmap, tbl.bits) {\n"
                "\t\t\tif (i >= CAM_MEM_BUFQ_MAX)\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tif (tbl.bufq[i].fd == fd) {\n"
                "\t\t\t\tis_internal = tbl.bufq[i].is_internal;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&tbl.m_lock);",
            ),
            (
                "\tint fd;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (idx >= CAM_MEM_BUFQ_MAX || idx <= 0) {\n"
                "\t\tCAM_ERR(CAM_MEM, \"Incorrect index\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tflags = tbl.bufq[idx].flags;\n"
                "\tmmu_hdls = tbl.bufq[idx].hdls;\n"
                "\tnum_hdls = tbl.bufq[idx].num_hdl;\n"
                "\tfd = tbl.bufq[idx].fd;\n"
                "\n"
                "\tCAM_DBG(CAM_MEM,\n"
                "\t\t\"unmap_hw_va : idx=%d, fd=%x, flags=0x%x, num_hdls=%d, client=%d\",\n"
                "\t\tidx, fd, flags, num_hdls, client);\n"
                "\n"
                "\tif (flags & CAM_MEM_FLAG_PROTECTED_MODE) {\n"
                "\t\tfor (i = 0; i < num_hdls; i++) {\n"
                "\t\t\trc = cam_smmu_unmap_stage2_iova(mmu_hdls[i], fd);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tCAM_ERR(CAM_MEM,\n"
                "\t\t\t\t\t\"Failed in secure unmap, i=%d, fd=%d, mmu_hdl=%d, rc=%d\",\n"
                "\t\t\t\t\ti, fd, mmu_hdls[i], rc);\n"
                "\t\t\t\tgoto unmap_end;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tfor (i = 0; i < num_hdls; i++) {\n"
                "\t\t\tif (client == CAM_SMMU_MAPPING_USER) {\n"
                "\t\t\t\trc = cam_smmu_unmap_user_iova(mmu_hdls[i],\n"
                "\t\t\t\t\tfd, region);\n"
                "\t\t\t} else if (client == CAM_SMMU_MAPPING_KERNEL) {\n"
                "\t\t\t\trc = cam_smmu_unmap_kernel_iova(mmu_hdls[i],\n"
                "\t\t\t\t\ttbl.bufq[idx].dma_buf, region);\n"
                "\t\t\t} else {\n"
                "\t\t\t\tCAM_ERR(CAM_MEM,\n"
                "\t\t\t\t\t\"invalid caller for unmapping : %d\",\n"
                "\t\t\t\t\tclient);\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tCAM_ERR(CAM_MEM,\n"
                "\t\t\t\t\t\"Failed in unmap, i=%d, fd=%d, mmu_hdl=%d, region=%d, rc=%d\",\n"
                "\t\t\t\t\ti, fd, mmu_hdls[i], region, rc);\n"
                "\t\t\t\tgoto unmap_end;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n"
                "\n"
                "unmap_end:\n"
                "\tCAM_ERR(CAM_MEM, \"unmapping failed\");\n"
                "\treturn rc;",
                "\tint fd;\n"
                "\tint rc = 0, last_err = 0;\n"
                "\n"
                "\tif (idx >= CAM_MEM_BUFQ_MAX || idx <= 0) {\n"
                "\t\tCAM_ERR(CAM_MEM, \"Incorrect index\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tflags = tbl.bufq[idx].flags;\n"
                "\tmmu_hdls = tbl.bufq[idx].hdls;\n"
                "\tnum_hdls = tbl.bufq[idx].num_hdl;\n"
                "\tfd = tbl.bufq[idx].fd;\n"
                "\n"
                "\tCAM_DBG(CAM_MEM,\n"
                "\t\t\"unmap_hw_va : idx=%d, fd=%x, flags=0x%x, num_hdls=%d, client=%d\",\n"
                "\t\tidx, fd, flags, num_hdls, client);\n"
                "\n"
                "\tif (flags & CAM_MEM_FLAG_PROTECTED_MODE) {\n"
                "\t\tfor (i = 0; i < num_hdls; i++) {\n"
                "\t\t\trc = cam_smmu_unmap_stage2_iova(mmu_hdls[i], fd);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tCAM_ERR(CAM_MEM,\n"
                "\t\t\t\t\t\"Failed in secure unmap, i=%d, fd=%d, mmu_hdl=%d, rc=%d\",\n"
                "\t\t\t\t\ti, fd, mmu_hdls[i], rc);\n"
                "\t\t\t\tlast_err = rc;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tfor (i = 0; i < num_hdls; i++) {\n"
                "\t\t\tif (client == CAM_SMMU_MAPPING_USER) {\n"
                "\t\t\t\trc = cam_smmu_unmap_user_iova(mmu_hdls[i],\n"
                "\t\t\t\t\tfd, region);\n"
                "\t\t\t} else if (client == CAM_SMMU_MAPPING_KERNEL) {\n"
                "\t\t\t\trc = cam_smmu_unmap_kernel_iova(mmu_hdls[i],\n"
                "\t\t\t\t\ttbl.bufq[idx].dma_buf, region);\n"
                "\t\t\t} else {\n"
                "\t\t\t\tCAM_ERR(CAM_MEM,\n"
                "\t\t\t\t\t\"invalid caller for unmapping : %d\",\n"
                "\t\t\t\t\tclient);\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tCAM_ERR(CAM_MEM,\n"
                "\t\t\t\t\t\"Failed in unmap, i=%d, fd=%d, mmu_hdl=%d, region=%d, rc=%d\",\n"
                "\t\t\t\t\ti, fd, mmu_hdls[i], region, rc);\n"
                "\t\t\t\tlast_err = rc;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (last_err)\n"
                "\t\tCAM_ERR(CAM_MEM, \"unmapping failed\");\n"
                "\treturn last_err;",
            ),
            (
                "\tmutex_lock(&tbl.m_lock);\n"
                "\tfor (i = 1; i < CAM_MEM_BUFQ_MAX; i++) {\n"
                "\t\tif (!tbl.bufq[i].active) {\n"
                "\t\t\tCAM_DBG(CAM_MEM,\n"
                "\t\t\t\t\"Buffer inactive at idx=%d, continuing\", i);\n"
                "\t\t\tcontinue;\n"
                "\t\t} else {\n"
                "\t\t\tCAM_DBG(CAM_MEM,\n"
                "\t\t\t\"Active buffer at idx=%d, possible leak needs unmapping\",\n"
                "\t\t\ti);\n"
                "\t\t\tcam_mem_mgr_unmap_active_buf(i);\n"
                "\t\t}\n"
                "\n"
                "\t\tmutex_lock(&tbl.bufq[i].q_lock);\n"
                "\t\tif (tbl.bufq[i].dma_buf) {\n"
                "\t\t\tdma_buf_put(tbl.bufq[i].dma_buf);\n"
                "\t\t\ttbl.bufq[i].dma_buf = NULL;\n"
                "\t\t}\n"
                "\t\ttbl.bufq[i].fd = -1;\n"
                "\t\ttbl.bufq[i].flags = 0;\n"
                "\t\ttbl.bufq[i].buf_handle = -1;\n"
                "\t\ttbl.bufq[i].vaddr = 0;\n"
                "\t\ttbl.bufq[i].len = 0;\n"
                "\t\tmemset(tbl.bufq[i].hdls, 0,\n"
                "\t\t\tsizeof(int32_t) * tbl.bufq[i].num_hdl);\n"
                "\t\ttbl.bufq[i].num_hdl = 0;\n"
                "\t\ttbl.bufq[i].dma_buf = NULL;\n"
                "\t\ttbl.bufq[i].active = false;\n"
                "\t\ttbl.bufq[i].release_deferred = false;\n"
                "\t\ttbl.bufq[i].is_internal = false;\n"
                "\t\tmutex_unlock(&tbl.bufq[i].q_lock);\n"
                "\t\tmutex_lock(&tbl.bufq[i].ref_lock);\n"
                "\t\tmemset(&tbl.bufq[i].krefcount, 0, sizeof(struct kref));\n"
                "\t\tmemset(&tbl.bufq[i].urefcount, 0, sizeof(struct kref));\n"
                "\t\tmutex_unlock(&tbl.bufq[i].ref_lock);\n"
                "\t}\n"
                "\n"
                "\tbitmap_zero(tbl.bitmap, tbl.bits);\n"
                "\t/* We need to reserve slot 0 because 0 is invalid */\n"
                "\tset_bit(0, tbl.bitmap);\n"
                "\tmutex_unlock(&tbl.m_lock);",
                "\tfor (i = 1; i < CAM_MEM_BUFQ_MAX; i++) {\n"
                "\t\tmutex_lock(&tbl.bufq[i].ref_lock);\n"
                "\t\tmutex_lock(&tbl.m_lock);\n"
                "\t\tmutex_lock(&tbl.bufq[i].q_lock);\n"
                "\t\tif (!tbl.bufq[i].active) {\n"
                "\t\t\tmutex_unlock(&tbl.bufq[i].q_lock);\n"
                "\t\t\tmutex_unlock(&tbl.m_lock);\n"
                "\t\t\tmutex_unlock(&tbl.bufq[i].ref_lock);\n"
                "\t\t\tCAM_DBG(CAM_MEM,\n"
                "\t\t\t\t\"Buffer inactive at idx=%d, continuing\", i);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tCAM_DBG(CAM_MEM,\n"
                "\t\t\t\"Active buffer at idx=%d, possible leak needs unmapping\",\n"
                "\t\t\ti);\n"
                "\t\tcam_mem_mgr_unmap_active_buf(i);\n"
                "\t\tif (tbl.bufq[i].dma_buf) {\n"
                "\t\t\tdma_buf_put(tbl.bufq[i].dma_buf);\n"
                "\t\t\ttbl.bufq[i].dma_buf = NULL;\n"
                "\t\t}\n"
                "\t\ttbl.bufq[i].fd = -1;\n"
                "\t\ttbl.bufq[i].flags = 0;\n"
                "\t\ttbl.bufq[i].buf_handle = -1;\n"
                "\t\ttbl.bufq[i].kmdvaddr = 0;\n"
                "\t\ttbl.bufq[i].vaddr = 0;\n"
                "\t\ttbl.bufq[i].len = 0;\n"
                "\t\tmemset(tbl.bufq[i].hdls, 0, sizeof(tbl.bufq[i].hdls));\n"
                "\t\ttbl.bufq[i].num_hdl = 0;\n"
                "\t\ttbl.bufq[i].active = false;\n"
                "\t\ttbl.bufq[i].release_deferred = false;\n"
                "\t\ttbl.bufq[i].is_internal = false;\n"
                "\t\tmemset(&tbl.bufq[i].krefcount, 0, sizeof(struct kref));\n"
                "\t\tmemset(&tbl.bufq[i].urefcount, 0, sizeof(struct kref));\n"
                "\t\tmutex_unlock(&tbl.bufq[i].q_lock);\n"
                "\t\tmutex_unlock(&tbl.m_lock);\n"
                "\t\tmutex_unlock(&tbl.bufq[i].ref_lock);\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&tbl.m_lock);\n"
                "\tif (tbl.bitmap) {\n"
                "\t\tbitmap_zero(tbl.bitmap, tbl.bits);\n"
                "\t\t/* We need to reserve slot 0 because 0 is invalid */\n"
                "\t\tset_bit(0, tbl.bitmap);\n"
                "\t}\n"
                "\tmutex_unlock(&tbl.m_lock);",
            ),
            (
                "\tdebugfs_remove_recursive(tbl.dentry);\n"
                "\tmutex_lock(&tbl.m_lock);\n"
                "\tbitmap_zero(tbl.bitmap, tbl.bits);\n"
                "\tkfree(tbl.bitmap);\n"
                "\ttbl.bitmap = NULL;",
                "\tdebugfs_remove_recursive(tbl.dentry);\n"
                "\ttbl.dentry = NULL;\n"
                "\tmutex_lock(&tbl.m_lock);\n"
                "\tif (tbl.bitmap) {\n"
                "\t\tbitmap_zero(tbl.bitmap, tbl.bits);\n"
                "\t\tkfree(tbl.bitmap);\n"
                "\t\ttbl.bitmap = NULL;\n"
                "\t}",
            ),
            (
                "\tenum cam_smmu_mapping_client client;\n"
                "\n"
                "\tif (idx >= CAM_MEM_BUFQ_MAX || idx <= 0) {\n"
                "\t\tCAM_ERR(CAM_MEM, \"Incorrect index\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tclient = tbl.bufq[idx].smmu_mapping_client;\n"
                "\n"
                "\tCAM_DBG(CAM_MEM, \"Flags = %X idx %d\", tbl.bufq[idx].flags, idx);\n"
                "\n"
                "\tmutex_lock(&tbl.m_lock);\n"
                "\tif ((!tbl.bufq[idx].active) &&\n"
                "\t\t(tbl.bufq[idx].vaddr) == 0) {\n"
                "\t\tCAM_WARN(CAM_MEM, \"Buffer at idx=%d is already unmapped,\",\n"
                "\t\t\tidx);\n"
                "\t\tmutex_unlock(&tbl.m_lock);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\t/* Deactivate the buffer queue to prevent multiple unmap */\n"
                "\tmutex_lock(&tbl.bufq[idx].q_lock);\n"
                "\ttbl.bufq[idx].active = false;\n"
                "\ttbl.bufq[idx].vaddr = 0;\n"
                "\ttbl.bufq[idx].release_deferred = false;\n"
                "\tmutex_unlock(&tbl.bufq[idx].q_lock);\n"
                "\tmutex_unlock(&tbl.m_lock);\n"
                "\n"
                "\tif (tbl.bufq[idx].flags & CAM_MEM_FLAG_KMD_ACCESS) {\n"
                "\t\tif (tbl.bufq[idx].dma_buf && tbl.bufq[idx].kmdvaddr) {\n"
                "\t\t\trc = cam_mem_util_unmap_cpu_va(tbl.bufq[idx].dma_buf,\n"
                "\t\t\t\ttbl.bufq[idx].kmdvaddr);\n"
                "\t\t\tif (rc)\n"
                "\t\t\t\tCAM_ERR(CAM_MEM,\n"
                "\t\t\t\t\t\"Failed, dmabuf=%pK, kmdvaddr=%pK\",\n"
                "\t\t\t\t\ttbl.bufq[idx].dma_buf,\n"
                "\t\t\t\t\t(void *) tbl.bufq[idx].kmdvaddr);\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\t/* SHARED flag gets precedence, all other flags after it */\n"
                "\tif (tbl.bufq[idx].flags & CAM_MEM_FLAG_HW_SHARED_ACCESS) {\n"
                "\t\tregion = CAM_SMMU_REGION_SHARED;\n"
                "\t} else {\n"
                "\t\tif (tbl.bufq[idx].flags & CAM_MEM_FLAG_HW_READ_WRITE)\n"
                "\t\t\tregion = CAM_SMMU_REGION_IO;\n"
                "\t}\n"
                "\n"
                "\tif ((tbl.bufq[idx].flags & CAM_MEM_FLAG_HW_READ_WRITE) ||\n"
                "\t\t(tbl.bufq[idx].flags & CAM_MEM_FLAG_HW_SHARED_ACCESS) ||\n"
                "\t\t(tbl.bufq[idx].flags & CAM_MEM_FLAG_PROTECTED_MODE)) {\n"
                "\t\tif (cam_mem_util_unmap_hw_va(idx, region, client))\n"
                "\t\t\tCAM_ERR(CAM_MEM, \"Failed, dmabuf=%pK\",\n"
                "\t\t\t\ttbl.bufq[idx].dma_buf);\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&tbl.m_lock);\n"
                "\tmutex_lock(&tbl.bufq[idx].q_lock);\n"
                "\ttbl.bufq[idx].flags = 0;\n"
                "\ttbl.bufq[idx].buf_handle = -1;\n"
                "\tmemset(tbl.bufq[idx].hdls, 0,\n"
                "\t\tsizeof(int32_t) * CAM_MEM_MMU_MAX_HANDLE);\n"
                "\n"
                "\tCAM_DBG(CAM_MEM,\n"
                "\t\t\"Ion buf at idx = %d freeing fd = %d, imported %d, dma_buf %pK\",\n"
                "\t\tidx, tbl.bufq[idx].fd,\n"
                "\t\ttbl.bufq[idx].is_imported,\n"
                "\t\ttbl.bufq[idx].dma_buf);\n"
                "\n"
                "\tdma_buf_put(tbl.bufq[idx].dma_buf);",
                "\tenum cam_smmu_mapping_client client;\n"
                "\tuint32_t flags;\n"
                "\tuintptr_t kmdvaddr;\n"
                "\tstruct dma_buf *dmabuf;\n"
                "\n"
                "\tif (idx >= CAM_MEM_BUFQ_MAX || idx <= 0) {\n"
                "\t\tCAM_ERR(CAM_MEM, \"Incorrect index\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&tbl.m_lock);\n"
                "\tmutex_lock(&tbl.bufq[idx].q_lock);\n"
                "\tif ((!tbl.bufq[idx].active) &&\n"
                "\t\t(tbl.bufq[idx].vaddr) == 0) {\n"
                "\t\tCAM_WARN(CAM_MEM, \"Buffer at idx=%d is already unmapped,\",\n"
                "\t\t\tidx);\n"
                "\t\tmutex_unlock(&tbl.bufq[idx].q_lock);\n"
                "\t\tmutex_unlock(&tbl.m_lock);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tclient = tbl.bufq[idx].smmu_mapping_client;\n"
                "\tflags = tbl.bufq[idx].flags;\n"
                "\tkmdvaddr = tbl.bufq[idx].kmdvaddr;\n"
                "\tdmabuf = tbl.bufq[idx].dma_buf;\n"
                "\n"
                "\t/* Deactivate the buffer queue to prevent multiple unmap */\n"
                "\ttbl.bufq[idx].active = false;\n"
                "\ttbl.bufq[idx].vaddr = 0;\n"
                "\ttbl.bufq[idx].kmdvaddr = 0;\n"
                "\ttbl.bufq[idx].release_deferred = false;\n"
                "\tmutex_unlock(&tbl.bufq[idx].q_lock);\n"
                "\tmutex_unlock(&tbl.m_lock);\n"
                "\n"
                "\tCAM_DBG(CAM_MEM, \"Flags = %X idx %d\", flags, idx);\n"
                "\n"
                "\tif (flags & CAM_MEM_FLAG_KMD_ACCESS) {\n"
                "\t\tif (dmabuf && kmdvaddr) {\n"
                "\t\t\trc = cam_mem_util_unmap_cpu_va(dmabuf, kmdvaddr);\n"
                "\t\t\tif (rc)\n"
                "\t\t\t\tCAM_ERR(CAM_MEM,\n"
                "\t\t\t\t\t\"Failed, dmabuf=%pK, kmdvaddr=%pK\",\n"
                "\t\t\t\t\tdmabuf, (void *)kmdvaddr);\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\t/* SHARED flag gets precedence, all other flags after it */\n"
                "\tif (flags & CAM_MEM_FLAG_HW_SHARED_ACCESS) {\n"
                "\t\tregion = CAM_SMMU_REGION_SHARED;\n"
                "\t} else {\n"
                "\t\tif (flags & CAM_MEM_FLAG_HW_READ_WRITE)\n"
                "\t\t\tregion = CAM_SMMU_REGION_IO;\n"
                "\t}\n"
                "\n"
                "\tif ((flags & CAM_MEM_FLAG_HW_READ_WRITE) ||\n"
                "\t\t(flags & CAM_MEM_FLAG_HW_SHARED_ACCESS) ||\n"
                "\t\t(flags & CAM_MEM_FLAG_PROTECTED_MODE)) {\n"
                "\t\tif (cam_mem_util_unmap_hw_va(idx, region, client))\n"
                "\t\t\tCAM_ERR(CAM_MEM, \"Failed, dmabuf=%pK\", dmabuf);\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&tbl.m_lock);\n"
                "\tmutex_lock(&tbl.bufq[idx].q_lock);\n"
                "\ttbl.bufq[idx].flags = 0;\n"
                "\ttbl.bufq[idx].buf_handle = -1;\n"
                "\tmemset(tbl.bufq[idx].hdls, 0,\n"
                "\t\tsizeof(int32_t) * CAM_MEM_MMU_MAX_HANDLE);\n"
                "\n"
                "\tCAM_DBG(CAM_MEM,\n"
                "\t\t\"Ion buf at idx = %d freeing fd = %d, imported %d, dma_buf %pK\",\n"
                "\t\tidx, tbl.bufq[idx].fd,\n"
                "\t\ttbl.bufq[idx].is_imported,\n"
                "\t\ttbl.bufq[idx].dma_buf);\n"
                "\n"
                "\tif (tbl.bufq[idx].dma_buf)\n"
                "\t\tdma_buf_put(tbl.bufq[idx].dma_buf);",
            ),
            (
                "\tif (!buf_handle) {\n"
                "\t\tCAM_ERR(CAM_MEM, \"Invalid buf_handle\");\n"
                "\t\treturn;\n"
                "\t}",
                "\tif (!atomic_read(&cam_mem_mgr_state)) {\n"
                "\t\tCAM_ERR(CAM_MEM, \"failed. mem_mgr not initialized\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (!buf_handle) {\n"
                "\t\tCAM_ERR(CAM_MEM, \"Invalid buf_handle\");\n"
                "\t\treturn;\n"
                "\t}",
            ),
            (
                "\tkref_put(&tbl.bufq[idx].krefcount, cam_mem_util_unmap_dummy);\n"
                "\n"
                "\tkrefcount = kref_read(&tbl.bufq[idx].krefcount);",
                "\tif (!kref_read(&tbl.bufq[idx].krefcount)) {\n"
                "\t\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                "\t\tCAM_ERR(CAM_MEM, \"Zero krefcount buf_handle: %u, idx: %d\",\n"
                "\t\t\tbuf_handle, idx);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tkref_put(&tbl.bufq[idx].krefcount, cam_mem_util_unmap_dummy);\n"
                "\n"
                "\tkrefcount = kref_read(&tbl.bufq[idx].krefcount);",
            ),
            (
                "\tCAM_DBG(CAM_MEM, \"Releasing hdl = %x, idx = %d\", cmd->buf_handle, idx);\n"
                "\tkref_put(&tbl.bufq[idx].urefcount, cam_mem_util_unmap_dummy);",
                "\tif (!kref_read(&tbl.bufq[idx].urefcount)) {\n"
                "\t\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                "\t\tCAM_ERR(CAM_MEM, \"Zero urefcount buf_handle: %u, idx: %d\",\n"
                "\t\t\tcmd->buf_handle, idx);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tCAM_DBG(CAM_MEM, \"Releasing hdl = %x, idx = %d\", cmd->buf_handle, idx);\n"
                "\tkref_put(&tbl.bufq[idx].urefcount, cam_mem_util_unmap_dummy);",
            ),
            (
                "\tif (!tbl.bufq[idx].active) {\n"
                "\t\tif (tbl.bufq[idx].vaddr == 0) {\n"
                "\t\t\tCAM_ERR(CAM_MEM, \"buffer is released already\");\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\t\tCAM_ERR(CAM_MEM, \"Released buffer state should be active\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (tbl.bufq[idx].buf_handle != inp->mem_handle) {\n"
                "\t\tCAM_ERR(CAM_MEM,\n"
                "\t\t\t\"Released buf handle not matching within table\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tCAM_DBG(CAM_MEM, \"Releasing hdl = %X\", inp->mem_handle);\n"
                "\tif (kref_put(&tbl.bufq[idx].krefcount, cam_mem_util_unmap_wrapper))\n"
                "\t\tCAM_DBG(CAM_MEM,\n"
                "\t\t\t\"Called unmap from here, buf_handle: %u, idx: %d\",\n"
                "\t\t\ttbl.bufq[idx].buf_handle, idx);\n"
                "\telse\n"
                "\t\trc = -EINVAL;\n"
                "\n"
                "\treturn rc;",
                "\tmutex_lock(&tbl.bufq[idx].ref_lock);\n"
                "\tif (!tbl.bufq[idx].active) {\n"
                "\t\tif (tbl.bufq[idx].vaddr == 0) {\n"
                "\t\t\tCAM_ERR(CAM_MEM, \"buffer is released already\");\n"
                "\t\t\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\t\tCAM_ERR(CAM_MEM, \"Released buffer state should be active\");\n"
                "\t\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (tbl.bufq[idx].buf_handle != inp->mem_handle ||\n"
                "\t\t!kref_read(&tbl.bufq[idx].krefcount)) {\n"
                "\t\tCAM_ERR(CAM_MEM,\n"
                "\t\t\t\"Released buf handle not matching within table\");\n"
                "\t\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tCAM_DBG(CAM_MEM, \"Releasing hdl = %X\", inp->mem_handle);\n"
                "\tif (kref_put(&tbl.bufq[idx].krefcount, cam_mem_util_unmap_wrapper))\n"
                "\t\tCAM_DBG(CAM_MEM,\n"
                "\t\t\t\"Called unmap from here, buf_handle: %u, idx: %d\",\n"
                "\t\t\tinp->mem_handle, idx);\n"
                "\telse\n"
                "\t\trc = -EINVAL;\n"
                "\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                "\n"
                "\treturn rc;",
            ),
            (
                "\tif (!tbl.bufq[idx].active) {\n"
                "\t\tif (tbl.bufq[idx].vaddr == 0) {\n"
                "\t\t\tCAM_ERR(CAM_MEM, \"buffer is released already\");\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\t\tCAM_ERR(CAM_MEM, \"Released buffer state should be active\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (tbl.bufq[idx].buf_handle != inp->mem_handle) {\n"
                "\t\tCAM_ERR(CAM_MEM,\n"
                "\t\t\t\"Released buf handle not matching within table\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (tbl.bufq[idx].num_hdl != 1) {\n"
                "\t\tCAM_ERR(CAM_MEM,\n"
                "\t\t\t\"Sec heap region should have only one smmu hdl\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\tmemcpy(&smmu_hdl, tbl.bufq[idx].hdls,\n"
                "\t\tsizeof(int32_t));\n"
                "\tif (inp->smmu_hdl != smmu_hdl) {\n"
                "\t\tCAM_ERR(CAM_MEM,\n"
                "\t\t\t\"Passed SMMU handle doesn't match with internal hdl\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\trc = cam_smmu_release_sec_heap(inp->smmu_hdl);\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_MEM,\n"
                "\t\t\t\"Sec heap region release failed\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\tCAM_DBG(CAM_MEM, \"Releasing hdl = %X\", inp->mem_handle);\n"
                "\tif (kref_put(&tbl.bufq[idx].krefcount, cam_mem_util_unmap_wrapper))\n"
                "\t\tCAM_DBG(CAM_MEM,\n"
                "\t\t\t\"Called unmap from here, buf_handle: %u, idx: %d\",\n"
                "\t\t\tinp->mem_handle, idx);\n"
                "\telse\n"
                "\t\trc = -EINVAL;\n"
                "\n"
                "\treturn rc;",
                "\tmutex_lock(&tbl.bufq[idx].ref_lock);\n"
                "\tif (!tbl.bufq[idx].active) {\n"
                "\t\tif (tbl.bufq[idx].vaddr == 0) {\n"
                "\t\t\tCAM_ERR(CAM_MEM, \"buffer is released already\");\n"
                "\t\t\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\t\tCAM_ERR(CAM_MEM, \"Released buffer state should be active\");\n"
                "\t\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (tbl.bufq[idx].buf_handle != inp->mem_handle ||\n"
                "\t\t!kref_read(&tbl.bufq[idx].krefcount)) {\n"
                "\t\tCAM_ERR(CAM_MEM,\n"
                "\t\t\t\"Released buf handle not matching within table\");\n"
                "\t\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (tbl.bufq[idx].num_hdl != 1) {\n"
                "\t\tCAM_ERR(CAM_MEM,\n"
                "\t\t\t\"Sec heap region should have only one smmu hdl\");\n"
                "\t\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\tmemcpy(&smmu_hdl, tbl.bufq[idx].hdls,\n"
                "\t\tsizeof(int32_t));\n"
                "\tif (inp->smmu_hdl != smmu_hdl) {\n"
                "\t\tCAM_ERR(CAM_MEM,\n"
                "\t\t\t\"Passed SMMU handle doesn't match with internal hdl\");\n"
                "\t\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\trc = cam_smmu_release_sec_heap(inp->smmu_hdl);\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_MEM,\n"
                "\t\t\t\"Sec heap region release failed\");\n"
                "\t\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\tCAM_DBG(CAM_MEM, \"Releasing hdl = %X\", inp->mem_handle);\n"
                "\tif (kref_put(&tbl.bufq[idx].krefcount, cam_mem_util_unmap_wrapper))\n"
                "\t\tCAM_DBG(CAM_MEM,\n"
                "\t\t\t\"Called unmap from here, buf_handle: %u, idx: %d\",\n"
                "\t\t\tinp->mem_handle, idx);\n"
                "\telse\n"
                "\t\trc = -EINVAL;\n"
                "\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                "\n"
                "\treturn rc;",
            ),
        ],
    )

    # =========================================================================
    # 6. techpack/camera/drivers/cam_req_mgr/cam_req_mgr_core.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_req_mgr/cam_req_mgr_core.c",
        "/* COS17_R10_W1A_CAM_REQ_MGR_CORE_FIX */",
        "cam_req_mgr_core.c NULL/bounds/div0/underflow/rollback/link ownership & watchdog guards",
        [
            (
                "static void __cam_req_mgr_inc_idx(int32_t *val, int32_t step, int32_t max_val)\n"
                "{\n"
                "\t*val = (*val + step) % max_val;\n"
                "}",
                "static void __cam_req_mgr_inc_idx(int32_t *val, int32_t step, int32_t max_val)\n"
                "{\n"
                "\tif (max_val <= 0) /* COS17_R10_W1A_CAM_REQ_MGR_CORE_FIX */\n"
                "\t\treturn;\n"
                "\t*val = (*val + step) % max_val;\n"
                "}",
            ),
            (
                "static void __cam_req_mgr_dec_idx(int32_t *val, int32_t step, int32_t max_val)\n"
                "{\n"
                "\t*val = *val - step;\n"
                "\tif (*val < 0)\n"
                "\t\t*val = max_val + (*val);\n"
                "}",
                "static void __cam_req_mgr_dec_idx(int32_t *val, int32_t step, int32_t max_val)\n"
                "{\n"
                "\tif (max_val <= 0)\n"
                "\t\treturn;\n"
                "\t*val = *val - step;\n"
                "\tif (*val < 0)\n"
                "\t\t*val = max_val + (*val);\n"
                "}",
            ),
            (
                "\t\tidx = apply_data[pd].idx;\n"
                "\t\tslot = &dev->pd_tbl->slot[idx];\n"
                "\n"
                "\t\tif ((slot->ops.dev_hdl == dev->dev_hdl) &&",
                "\t\tidx = apply_data[pd].idx;\n"
                "\t\tif (!dev->pd_tbl || idx < 0 || idx >= dev->pd_tbl->num_slots)\n"
                "\t\t\tcontinue;\n"
                "\t\tslot = &dev->pd_tbl->slot[idx];\n"
                "\n"
                "\t\tif ((slot->ops.dev_hdl == dev->dev_hdl) &&",
            ),
            (
                "\t\tCAM_DBG(CAM_REQ,\n"
                "\t\t\t\"Notify_frame_skip: pd %d req_id %lld\",\n"
                "\t\t\tlink->link_hdl, pd, apply_data[pd].req_id);",
                "\t\tCAM_DBG(CAM_REQ,\n"
                "\t\t\t\"Notify_frame_skip: link_hdl 0x%x pd %d req_id %lld\",\n"
                "\t\t\tlink->link_hdl, pd, apply_data[pd].req_id);",
            ),
            (
                "\tslot = &in_q->slot[idx];\n"
                "\tCAM_DBG(CAM_CRM, \"RESET: idx: %d: slot->status %d\", idx, slot->status);\n"
                "\n"
                "\t/* Check if CSL has already pushed new request*/\n"
                "\tif (slot->status == CRM_SLOT_STATUS_REQ_ADDED ||\n"
                "\t\tin_q->last_applied_idx == idx ||\n"
                "\t\tidx < 0)\n"
                "\t\treturn;",
                "\tif (idx < 0 || idx >= in_q->num_slots)\n"
                "\t\treturn;\n"
                "\n"
                "\tslot = &in_q->slot[idx];\n"
                "\tCAM_DBG(CAM_CRM, \"RESET: idx: %d: slot->status %d\", idx, slot->status);\n"
                "\n"
                "\t/* Check if CSL has already pushed new request*/\n"
                "\tif (slot->status == CRM_SLOT_STATUS_REQ_ADDED ||\n"
                "\t\tin_q->last_applied_idx == idx)\n"
                "\t\treturn;",
            ),
            (
                "\t\tidx = apply_data[pd].idx;\n"
                "\t\tslot = &dev->pd_tbl->slot[idx];\n"
                "\n"
                "\t\tif (slot->ops.dev_hdl < 0) {",
                "\t\tidx = apply_data[pd].idx;\n"
                "\t\tif (!dev->pd_tbl || idx < 0 || idx >= dev->pd_tbl->num_slots)\n"
                "\t\t\tcontinue;\n"
                "\t\tslot = &dev->pd_tbl->slot[idx];\n"
                "\n"
                "\t\tif (slot->ops.dev_hdl < 0) {",
            ),
            (
                "\t\t\tidx = apply_data[pd].idx;\n"
                "\t\t\tslot = &dev->pd_tbl->slot[idx];\n"
                "\t\t\tapply_req.report_if_bubble =",
                "\t\t\tidx = apply_data[pd].idx;\n"
                "\t\t\tif (!dev->pd_tbl || idx < 0 || idx >= dev->pd_tbl->num_slots)\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tslot = &dev->pd_tbl->slot[idx];\n"
                "\t\t\tapply_req.report_if_bubble =",
            ),
            (
                "\t\tif (link->sof_timestamp - sync_link->sof_timestamp >\n"
                "\t\t\tsync_frame_duration / 2)",
                "\t\tif (link->sof_timestamp > sync_link->sof_timestamp &&\n"
                "\t\t\t(link->sof_timestamp - sync_link->sof_timestamp) >\n"
                "\t\t\tsync_frame_duration / 2)",
            ),
            (
                "\tin_q = link->req.in_q;\n"
                "\t/*\n"
                "\t * Check if new read index,",
                "\tin_q = link->req.in_q;\n"
                "\tif (!in_q || in_q->num_slots <= 0 || in_q->rd_idx < 0 ||\n"
                "\t\tin_q->rd_idx >= in_q->num_slots) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\t/*\n"
                "\t * Check if new read index,",
            ),
            (
                "\t\tif (in_q->last_applied_idx >= 0)\n"
                "\t\t\tlast_applied_req_id =\n"
                "\t\t\t\tin_q->slot[in_q->last_applied_idx].req_id;",
                "\t\tif (in_q->last_applied_idx >= 0 &&\n"
                "\t\t\tin_q->last_applied_idx < in_q->num_slots &&\n"
                "\t\t\tin_q->num_slots <= MAX_REQ_SLOTS)\n"
                "\t\t\tlast_applied_req_id =\n"
                "\t\t\t\tin_q->slot[in_q->last_applied_idx].req_id;",
            ),
            (
                "\tlink = (struct cam_req_mgr_core_link *)timer->parent;\n"
                "\n"
                "\ttask = cam_req_mgr_workq_get_task(link->workq);",
                "\tlink = (struct cam_req_mgr_core_link *)timer->parent;\n"
                "\tif (!link || !link->workq)\n"
                "\t\treturn;\n"
                "\n"
                "\ttask = cam_req_mgr_workq_get_task(link->workq);",
            ),
            (
                "static int __cam_req_mgr_create_subdevs(\n"
                "\tstruct cam_req_mgr_connected_device **l_dev, int32_t num_dev)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\t*l_dev = kzalloc(sizeof(struct cam_req_mgr_connected_device) *\n"
                "\t\tnum_dev, GFP_KERNEL);\n"
                "\tif (!*l_dev)\n"
                "\t\trc = -ENOMEM;\n"
                "\n"
                "\treturn rc;\n"
                "}",
                "static int __cam_req_mgr_create_subdevs(\n"
                "\tstruct cam_req_mgr_connected_device **l_dev, int32_t num_dev)\n"
                "{\n"
                "\tif (!l_dev || num_dev <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t*l_dev = kcalloc(num_dev,\n"
                "\t\tsizeof(struct cam_req_mgr_connected_device), GFP_KERNEL);\n"
                "\tif (!*l_dev)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\treturn 0;\n"
                "}",
            ),
            (
                "\tfor (i = 0; i < MAXIMUM_LINKS_PER_SESSION; i++) {\n"
                "\t\tif (session->links[i] == link)\n"
                "\t\t\tsession->links[i] = NULL;\n"
                "\t\tfor (j = 0; j < MAXIMUM_LINKS_PER_SESSION - 1; j++) {\n"
                "\t\t\tif (link->sync_link[j]) {\n"
                "\t\t\t\tif (link->sync_link[j] == session->links[i])\n"
                "\t\t\t\t\tsession->links[i]->sync_link[j] = NULL;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}",
                "\tfor (i = 0; i < MAXIMUM_LINKS_PER_SESSION; i++) {\n"
                "\t\tif (session->links[i] == link) {\n"
                "\t\t\tsession->links[i] = NULL;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tif (!session->links[i])\n"
                "\t\t\tcontinue;\n"
                "\t\tfor (j = 0; j < MAXIMUM_LINKS_PER_SESSION - 1; j++) {\n"
                "\t\t\tif (session->links[i]->sync_link[j] == link)\n"
                "\t\t\t\tsession->links[i]->sync_link[j] = NULL;\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\tin_q = link->req.in_q;\n"
                "\n"
                "\ttrace_cam_flush_req(link, flush_info);",
                "\tin_q = link->req.in_q;\n"
                "\tif (!in_q || in_q->num_slots <= 0) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\ttrace_cam_flush_req(link, flush_info);",
            ),
            (
                "\tin_q = link->req.in_q;\n"
                "\n"
                "\tCAM_DBG(CAM_CRM,\n"
                "\t\t\"link_hdl %x req_id %lld at slot %d sync_mode %d is_master %d exp_timeout_val %d ms\",",
                "\tin_q = link->req.in_q;\n"
                "\tif (!in_q || in_q->num_slots <= 0) {\n"
                "\t\tcomplete(&link->workq_comp);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tCAM_DBG(CAM_CRM,\n"
                "\t\t\"link_hdl %x req_id %lld at slot %d sync_mode %d is_master %d exp_timeout_val %d ms\",",
            ),
            (
                "\tif (!tbl) {\n"
                "\t\tCAM_ERR_RATE_LIMIT(CAM_CRM, \"dev_hdl not found %x, %x %x\",\n"
                "\t\t\tadd_req->dev_hdl,\n"
                "\t\t\tlink->l_dev[0].dev_hdl,\n"
                "\t\t\tlink->l_dev[1].dev_hdl);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}",
                "\tif (!tbl) {\n"
                "\t\tCAM_ERR_RATE_LIMIT(CAM_CRM, \"dev_hdl not found %x, %x %x\",\n"
                "\t\t\tadd_req->dev_hdl,\n"
                "\t\t\t(link->l_dev && link->num_devs > 0) ?\n"
                "\t\t\t\tlink->l_dev[0].dev_hdl : 0,\n"
                "\t\t\t(link->l_dev && link->num_devs > 1) ?\n"
                "\t\t\t\tlink->l_dev[1].dev_hdl : 0);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}",
            ),
            (
                "\tin_q = link->req.in_q;\n"
                "\n"
                "\tmutex_lock(&link->req.lock);\n"
                "\tif (err_info->error == CRM_KMD_ERR_BUBBLE) {",
                "\tin_q = link->req.in_q;\n"
                "\tif (!in_q || in_q->num_slots <= 0) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&link->req.lock);\n"
                "\tif (err_info->error == CRM_KMD_ERR_BUBBLE) {",
            ),
            (
                "\t\t\tif (link->sync_link[0]) {\n"
                "\t\t\t\tin_q->slot[idx].sync_mode = 0;\n"
                "\t\t\t\t__cam_req_mgr_inc_idx(&idx, 1,\n"
                "\t\t\t\t\tlink->req.l_tbl->num_slots);\n"
                "\t\t\t\tin_q->slot[idx].sync_mode = 0;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\t/* The next req may also be applied */\n"
                "\t\t\tidx = in_q->rd_idx;\n"
                "\t\t\t__cam_req_mgr_inc_idx(&idx, 1,\n"
                "\t\t\t\tlink->req.l_tbl->num_slots);",
                "\t\t\tif (link->sync_link[0]) {\n"
                "\t\t\t\tin_q->slot[idx].sync_mode = 0;\n"
                "\t\t\t\t__cam_req_mgr_inc_idx(&idx, 1,\n"
                "\t\t\t\t\tin_q->num_slots);\n"
                "\t\t\t\tin_q->slot[idx].sync_mode = 0;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\t/* The next req may also be applied */\n"
                "\t\t\tidx = in_q->rd_idx;\n"
                "\t\t\t__cam_req_mgr_inc_idx(&idx, 1,\n"
                "\t\t\t\tin_q->num_slots);",
            ),
            (
                "\tin_q = link->req.in_q;\n"
                "\n"
                "\tmutex_lock(&link->req.lock);\n"
                "\n"
                "\tif (trigger_data->trigger == CAM_TRIGGER_POINT_SOF) {",
                "\tin_q = link->req.in_q;\n"
                "\tif (!in_q || in_q->num_slots <= 0) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&link->req.lock);\n"
                "\n"
                "\tif (trigger_data->trigger == CAM_TRIGGER_POINT_SOF) {",
            ),
            (
                "\tmutex_lock(&link->lock);\n"
                "\t/* Validate if req id is present in input queue */\n"
                "\tidx = __cam_req_mgr_find_slot_for_req(link->req.in_q, add_req->req_id);",
                "\tmutex_lock(&link->lock);\n"
                "\tif (!link->req.in_q) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\t/* Validate if req id is present in input queue */\n"
                "\tidx = __cam_req_mgr_find_slot_for_req(link->req.in_q, add_req->req_id);",
            ),
            (
                "\tcrm_timer_reset(link->watchdog);\n"
                "\tlink->watchdog->pause_timer = true;\n"
                "\tspin_unlock_bh(&link->link_state_spin_lock);",
                "\tif (link->watchdog) {\n"
                "\t\tcrm_timer_reset(link->watchdog);\n"
                "\t\tlink->watchdog->pause_timer = true;\n"
                "\t}\n"
                "\tspin_unlock_bh(&link->link_state_spin_lock);",
            ),
            (
                "\tint                                     rc = 0, i = 0, num_devices = 0;\n"
                "\tstruct cam_req_mgr_core_dev_link_setup  link_data;\n"
                "\tstruct cam_req_mgr_connected_device    *dev;\n"
                "\tstruct cam_req_mgr_req_tbl             *pd_tbl;\n"
                "\tenum cam_pipeline_delay                 max_delay;\n"
                "\tuint32_t num_trigger_devices = 0;\n"
                "\tif (link_info->version == VERSION_1) {\n"
                "\t\tif (link_info->u.link_info_v1.num_devices >\n"
                "\t\t\tCAM_REQ_MGR_MAX_HANDLES)\n"
                "\t\t\treturn -EPERM;\n"
                "\t} else if (link_info->version == VERSION_2) {\n"
                "\t\tif (link_info->u.link_info_v2.num_devices >\n"
                "\t\t\tCAM_REQ_MGR_MAX_HANDLES_V2)\n"
                "\t\t\treturn -EPERM;\n"
                "\t}\n"
                "\n"
                "\tmutex_init(&link->req.lock);\n"
                "\tCAM_DBG(CAM_CRM, \"LOCK_DBG in_q lock %pK\", &link->req.lock);\n"
                "\tlink->req.num_tbl = 0;\n"
                "\n"
                "\trc = __cam_req_mgr_setup_in_q(&link->req);\n"
                "\tif (rc < 0)\n"
                "\t\treturn rc;",
                "\tint                                     rc = 0, i = 0, num_devices = 0;\n"
                "\tint                                     linked_devs = 0;\n"
                "\tstruct cam_req_mgr_core_dev_link_setup  link_data;\n"
                "\tstruct cam_req_mgr_connected_device    *dev;\n"
                "\tstruct cam_req_mgr_req_tbl             *pd_tbl;\n"
                "\tenum cam_pipeline_delay                 max_delay;\n"
                "\tuint32_t num_trigger_devices = 0;\n"
                "\tif (link_info->version == VERSION_1) {\n"
                "\t\tif (!link_info->u.link_info_v1.num_devices ||\n"
                "\t\t\tlink_info->u.link_info_v1.num_devices >\n"
                "\t\t\tCAM_REQ_MGR_MAX_HANDLES)\n"
                "\t\t\treturn -EPERM;\n"
                "\t} else if (link_info->version == VERSION_2) {\n"
                "\t\tif (!link_info->u.link_info_v2.num_devices ||\n"
                "\t\t\tlink_info->u.link_info_v2.num_devices >\n"
                "\t\t\tCAM_REQ_MGR_MAX_HANDLES_V2)\n"
                "\t\t\treturn -EPERM;\n"
                "\t}\n"
                "\n"
                "\tmutex_init(&link->req.lock);\n"
                "\tCAM_DBG(CAM_CRM, \"LOCK_DBG in_q lock %pK\", &link->req.lock);\n"
                "\tlink->req.num_tbl = 0;\n"
                "\n"
                "\trc = __cam_req_mgr_setup_in_q(&link->req);\n"
                "\tif (rc < 0) {\n"
                "\t\tmutex_destroy(&link->req.lock);\n"
                "\t\treturn rc;\n"
                "\t}",
            ),
            (
                "\t\t/* Communicate with dev to establish the link */\n"
                "\t\tdev->ops->link_setup(&link_data);\n"
                "\n"
                "\t\tif (link->max_delay < dev->dev_info.p_delay)\n"
                "\t\t\tlink->max_delay = dev->dev_info.p_delay;\n"
                "\t}\n"
                "\tlink->num_devs = num_devices;\n"
                "\n"
                "\t/* Assign id for pd tables */\n"
                "\t__cam_req_mgr_tbl_set_id(link->req.l_tbl, &link->req);\n"
                "\n"
                "\t/* At start, expect max pd devices, all are in skip state */\n"
                "\t__cam_req_mgr_tbl_set_all_skip_cnt(&link->req.l_tbl);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "error:\n"
                "\t__cam_req_mgr_destroy_link_info(link);\n"
                "\treturn rc;",
                "\t\t/* Communicate with dev to establish the link */\n"
                "\t\tdev->ops->link_setup(&link_data);\n"
                "\t\tlinked_devs++;\n"
                "\n"
                "\t\tif (link->max_delay < dev->dev_info.p_delay)\n"
                "\t\t\tlink->max_delay = dev->dev_info.p_delay;\n"
                "\t}\n"
                "\tlink->num_devs = num_devices;\n"
                "\n"
                "\t/* Assign id for pd tables */\n"
                "\t__cam_req_mgr_tbl_set_id(link->req.l_tbl, &link->req);\n"
                "\n"
                "\t/* At start, expect max pd devices, all are in skip state */\n"
                "\t__cam_req_mgr_tbl_set_all_skip_cnt(&link->req.l_tbl);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "error:\n"
                "\tif (linked_devs > 0) {\n"
                "\t\tlink->num_devs = linked_devs;\n"
                "\t\t__cam_req_mgr_disconnect_link(link);\n"
                "\t}\n"
                "\t__cam_req_mgr_destroy_link_info(link);\n"
                "\treturn rc;",
            ),
            (
                "\tkfree(cam_session);\n"
                "\n"
                "\trc = cam_destroy_session_hdl(ses_info->session_hdl);\n"
                "\tif (rc < 0)\n"
                "\t\tCAM_ERR(CAM_CRM, \"unable to destroy session_hdl = %x rc %d\",\n"
                "\t\t\tses_info->session_hdl, rc);",
                "\trc = cam_destroy_session_hdl(ses_info->session_hdl);\n"
                "\tif (rc < 0)\n"
                "\t\tCAM_ERR(CAM_CRM, \"unable to destroy session_hdl = %x rc %d\",\n"
                "\t\t\tses_info->session_hdl, rc);\n"
                "\n"
                "\tkfree(cam_session);",
            ),
            (
                "\tif (link_info->u.link_info_v1.num_devices > CAM_REQ_MGR_MAX_HANDLES) {",
                "\tif (!link_info->u.link_info_v1.num_devices ||\n"
                "\t\tlink_info->u.link_info_v1.num_devices > CAM_REQ_MGR_MAX_HANDLES) {",
            ),
            (
                "\t/* Using device ops query connected devs, prepare request tables */\n"
                "\trc = __cam_req_mgr_setup_link_info(link, link_info);\n"
                "\tif (rc < 0)\n"
                "\t\tgoto setup_failed;\n"
                "\n"
                "\tspin_lock_bh(&link->link_state_spin_lock);\n"
                "\tlink->state = CAM_CRM_LINK_STATE_READY;\n"
                "\tspin_unlock_bh(&link->link_state_spin_lock);\n"
                "\n"
                "\t/* Create worker for current link */\n"
                "\tsnprintf(buf, sizeof(buf), \"%x-%x\",\n"
                "\t\tlink_info->u.link_info_v1.session_hdl, link->link_hdl);\n"
                "\twq_flag = CAM_WORKQ_FLAG_HIGH_PRIORITY | CAM_WORKQ_FLAG_SERIAL;\n"
                "\trc = cam_req_mgr_workq_create(buf, CRM_WORKQ_NUM_TASKS,\n"
                "\t\t&link->workq, CRM_WORKQ_USAGE_NON_IRQ, wq_flag,\n"
                "\t\tcam_req_mgr_process_workq_link_worker);\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_CRM, \"FATAL: unable to create worker\");\n"
                "\t\t__cam_req_mgr_destroy_link_info(link);\n"
                "\t\tgoto setup_failed;\n"
                "\t}\n"
                "\n"
                "\t/* Assign payload to workqueue tasks */\n"
                "\trc = __cam_req_mgr_setup_payload(link->workq);\n"
                "\tif (rc < 0) {\n"
                "\t\t__cam_req_mgr_destroy_link_info(link);\n"
                "\t\tcam_req_mgr_workq_destroy(&link->workq);\n"
                "\t\tgoto setup_failed;\n"
                "\t}\n"
                "\n"
                "\tmutex_unlock(&link->lock);",
                "\t/* Using device ops query connected devs, prepare request tables */\n"
                "\trc = __cam_req_mgr_setup_link_info(link, link_info);\n"
                "\tif (rc < 0)\n"
                "\t\tgoto setup_failed;\n"
                "\n"
                "\t/* Create worker for current link */\n"
                "\tsnprintf(buf, sizeof(buf), \"%x-%x\",\n"
                "\t\tlink_info->u.link_info_v1.session_hdl, link->link_hdl);\n"
                "\twq_flag = CAM_WORKQ_FLAG_HIGH_PRIORITY | CAM_WORKQ_FLAG_SERIAL;\n"
                "\trc = cam_req_mgr_workq_create(buf, CRM_WORKQ_NUM_TASKS,\n"
                "\t\t&link->workq, CRM_WORKQ_USAGE_NON_IRQ, wq_flag,\n"
                "\t\tcam_req_mgr_process_workq_link_worker);\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_CRM, \"FATAL: unable to create worker\");\n"
                "\t\t__cam_req_mgr_disconnect_link(link);\n"
                "\t\t__cam_req_mgr_destroy_link_info(link);\n"
                "\t\tgoto setup_failed;\n"
                "\t}\n"
                "\n"
                "\t/* Assign payload to workqueue tasks */\n"
                "\trc = __cam_req_mgr_setup_payload(link->workq);\n"
                "\tif (rc < 0) {\n"
                "\t\t__cam_req_mgr_disconnect_link(link);\n"
                "\t\t__cam_req_mgr_destroy_link_info(link);\n"
                "\t\tcam_req_mgr_workq_destroy(&link->workq);\n"
                "\t\tgoto setup_failed;\n"
                "\t}\n"
                "\n"
                "\tspin_lock_bh(&link->link_state_spin_lock);\n"
                "\tlink->state = CAM_CRM_LINK_STATE_READY;\n"
                "\tspin_unlock_bh(&link->link_state_spin_lock);\n"
                "\n"
                "\tmutex_unlock(&link->lock);",
            ),
            (
                "\tif (link_info->u.link_info_v2.num_devices >\n"
                "\t\tCAM_REQ_MGR_MAX_HANDLES_V2) {",
                "\tif (!link_info->u.link_info_v2.num_devices ||\n"
                "\t\tlink_info->u.link_info_v2.num_devices >\n"
                "\t\tCAM_REQ_MGR_MAX_HANDLES_V2) {",
            ),
            (
                "\t/* Using device ops query connected devs, prepare request tables */\n"
                "\trc = __cam_req_mgr_setup_link_info(link, link_info);\n"
                "\tif (rc < 0)\n"
                "\t\tgoto setup_failed;\n"
                "\n"
                "\tspin_lock_bh(&link->link_state_spin_lock);\n"
                "\tlink->state = CAM_CRM_LINK_STATE_READY;\n"
                "\tspin_unlock_bh(&link->link_state_spin_lock);\n"
                "\n"
                "\t/* Create worker for current link */\n"
                "\tsnprintf(buf, sizeof(buf), \"%x-%x\",\n"
                "\t\tlink_info->u.link_info_v2.session_hdl, link->link_hdl);\n"
                "\twq_flag = CAM_WORKQ_FLAG_HIGH_PRIORITY | CAM_WORKQ_FLAG_SERIAL;\n"
                "\trc = cam_req_mgr_workq_create(buf, CRM_WORKQ_NUM_TASKS,\n"
                "\t\t&link->workq, CRM_WORKQ_USAGE_NON_IRQ, wq_flag,\n"
                "\t\tcam_req_mgr_process_workq_link_worker);\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_CRM, \"FATAL: unable to create worker\");\n"
                "\t\t__cam_req_mgr_destroy_link_info(link);\n"
                "\t\tgoto setup_failed;\n"
                "\t}\n"
                "\n"
                "\t/* Assign payload to workqueue tasks */\n"
                "\trc = __cam_req_mgr_setup_payload(link->workq);\n"
                "\tif (rc < 0) {\n"
                "\t\t__cam_req_mgr_destroy_link_info(link);\n"
                "\t\tcam_req_mgr_workq_destroy(&link->workq);\n"
                "\t\tgoto setup_failed;\n"
                "\t}\n"
                "\n"
                "\tlink->trigger_cnt[0][CAM_TRIGGER_POINT_SOF] = 0;",
                "\t/* Using device ops query connected devs, prepare request tables */\n"
                "\trc = __cam_req_mgr_setup_link_info(link, link_info);\n"
                "\tif (rc < 0)\n"
                "\t\tgoto setup_failed;\n"
                "\n"
                "\t/* Create worker for current link */\n"
                "\tsnprintf(buf, sizeof(buf), \"%x-%x\",\n"
                "\t\tlink_info->u.link_info_v2.session_hdl, link->link_hdl);\n"
                "\twq_flag = CAM_WORKQ_FLAG_HIGH_PRIORITY | CAM_WORKQ_FLAG_SERIAL;\n"
                "\trc = cam_req_mgr_workq_create(buf, CRM_WORKQ_NUM_TASKS,\n"
                "\t\t&link->workq, CRM_WORKQ_USAGE_NON_IRQ, wq_flag,\n"
                "\t\tcam_req_mgr_process_workq_link_worker);\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_CRM, \"FATAL: unable to create worker\");\n"
                "\t\t__cam_req_mgr_disconnect_link(link);\n"
                "\t\t__cam_req_mgr_destroy_link_info(link);\n"
                "\t\tgoto setup_failed;\n"
                "\t}\n"
                "\n"
                "\t/* Assign payload to workqueue tasks */\n"
                "\trc = __cam_req_mgr_setup_payload(link->workq);\n"
                "\tif (rc < 0) {\n"
                "\t\t__cam_req_mgr_disconnect_link(link);\n"
                "\t\t__cam_req_mgr_destroy_link_info(link);\n"
                "\t\tcam_req_mgr_workq_destroy(&link->workq);\n"
                "\t\tgoto setup_failed;\n"
                "\t}\n"
                "\n"
                "\tspin_lock_bh(&link->link_state_spin_lock);\n"
                "\tlink->state = CAM_CRM_LINK_STATE_READY;\n"
                "\tspin_unlock_bh(&link->link_state_spin_lock);\n"
                "\n"
                "\tlink->trigger_cnt[0][CAM_TRIGGER_POINT_SOF] = 0;",
            ),
            (
                "\tlink = cam_get_link_priv(unlink_info->link_hdl);\n"
                "\tif (!link || (link->link_hdl != unlink_info->link_hdl)) {",
                "\tlink = cam_get_link_priv(unlink_info->link_hdl);\n"
                "\tif (!link || (link->link_hdl != unlink_info->link_hdl) ||\n"
                "\t\t(link->parent != cam_session)) {",
            ),
            (
                "\t\tlink[i] = cam_get_link_priv(sync_info->link_hdls[i]);\n"
                "\t\tif (!link[i] || (link[i]->link_hdl != sync_info->link_hdls[i])) {\n"
                "\t\t\tCAM_ERR(CAM_CRM, \"link: %s, sync_info->link_hdl:%x, link->link_hdl:%x\",\n"
                "\t\t\t\tCAM_IS_NULL_TO_STR(link), sync_info->link_hdls[i],",
                "\t\tlink[i] = cam_get_link_priv(sync_info->link_hdls[i]);\n"
                "\t\tif (!link[i] || (link[i]->link_hdl != sync_info->link_hdls[i]) ||\n"
                "\t\t\t(link[i]->parent != cam_session)) {\n"
                "\t\t\tCAM_ERR(CAM_CRM, \"link: %s, sync_info->link_hdl:%x, link->link_hdl:%x\",\n"
                "\t\t\t\tCAM_IS_NULL_TO_STR(link[i]), sync_info->link_hdls[i],",
            ),
            (
                "\tlink = cam_get_link_priv(flush_info->link_hdl);\n"
                "\tif (!link || (link->link_hdl != flush_info->link_hdl)) {",
                "\tlink = cam_get_link_priv(flush_info->link_hdl);\n"
                "\tif (!link || (link->link_hdl != flush_info->link_hdl) ||\n"
                "\t\t(link->parent != session)) {",
            ),
            (
                "\trc = cam_req_mgr_workq_enqueue_task(task, link, CRM_TASK_PRIORITY_0);\n"
                "\n"
                "\t/* Blocking call */\n"
                "\trc = wait_for_completion_timeout(",
                "\trc = cam_req_mgr_workq_enqueue_task(task, link, CRM_TASK_PRIORITY_0);\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_CRM, \"Failed to enqueue flush task rc=%d\", rc);\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\t/* Blocking call */\n"
                "\trc = wait_for_completion_timeout(",
            ),
            (
                "\t\t\tinit_timeout = (2 * control->init_timeout[i]);\n"
                "\t\t\tCAM_DBG(CAM_CRM,\n"
                "\t\t\t\t\"Activate link: 0x%x init_timeout: %d ms\",\n"
                "\t\t\t\tlink->link_hdl, control->init_timeout[i]);\n"
                "\t\t\t/* Start SOF watchdog timer */\n"
                "\t\t\trc = crm_timer_init(&link->watchdog,\n"
                "\t\t\t\t(init_timeout + CAM_REQ_MGR_WATCHDOG_TIMEOUT),\n"
                "\t\t\t\tlink, &__cam_req_mgr_sof_freeze);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tCAM_ERR(CAM_CRM,\n"
                "\t\t\t\t\t\"SOF timer start fails: link=0x%x\",\n"
                "\t\t\t\t\tlink->link_hdl);\n"
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t}\n"
                "\t\t\t/* Pause the timer before sensor stream on */\n"
                "\t\t\tlink->watchdog->pause_timer = true;",
                "\t\t\tinit_timeout = control->init_timeout[i];\n"
                "\t\t\tif (init_timeout < 0)\n"
                "\t\t\t\tinit_timeout = 0;\n"
                "\t\t\telse if (init_timeout > CAM_REQ_MGR_WATCHDOG_TIMEOUT_MAX / 2)\n"
                "\t\t\t\tinit_timeout = CAM_REQ_MGR_WATCHDOG_TIMEOUT_MAX / 2;\n"
                "\t\t\tinit_timeout *= 2;\n"
                "\t\t\tCAM_DBG(CAM_CRM,\n"
                "\t\t\t\t\"Activate link: 0x%x init_timeout: %d ms\",\n"
                "\t\t\t\tlink->link_hdl, control->init_timeout[i]);\n"
                "\t\t\t/* Start SOF watchdog timer */\n"
                "\t\t\trc = crm_timer_init(&link->watchdog,\n"
                "\t\t\t\t(init_timeout + CAM_REQ_MGR_WATCHDOG_TIMEOUT),\n"
                "\t\t\t\tlink, &__cam_req_mgr_sof_freeze);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tCAM_ERR(CAM_CRM,\n"
                "\t\t\t\t\t\"SOF timer start fails: link=0x%x\",\n"
                "\t\t\t\t\tlink->link_hdl);\n"
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t} else if (link->watchdog) {\n"
                "\t\t\t\t/* Pause the timer before sensor stream on */\n"
                "\t\t\t\tlink->watchdog->pause_timer = true;\n"
                "\t\t\t}",
            ),
            (
                "\tlink = cam_get_link_priv(dump_req->link_hdl);\n"
                "\tif (!link || (link->link_hdl != dump_req->link_hdl)) {",
                "\tlink = cam_get_link_priv(dump_req->link_hdl);\n"
                "\tif (!link || (link->link_hdl != dump_req->link_hdl) ||\n"
                "\t\t(link->parent != session)) {",
            ),
            (
                "\tCAM_INFO(CAM_REQ, \"req %llu, offset %zu\",\n"
                "\t\tdump_req->issue_req_id, dump_req->offset);\n"
                "end:\n"
                "\tmutex_unlock(&g_crm_core_dev->crm_lock);\n"
                "\treturn 0;",
                "\trc = 0;\n"
                "\tCAM_INFO(CAM_REQ, \"req %llu, offset %zu\",\n"
                "\t\tdump_req->issue_req_id, dump_req->offset);\n"
                "end:\n"
                "\tmutex_unlock(&g_crm_core_dev->crm_lock);\n"
                "\treturn rc;",
            ),
        ],
    )

    # =========================================================================
    # 7. techpack/camera/drivers/cam_req_mgr/cam_req_mgr_debug.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_req_mgr/cam_req_mgr_debug.c",
        "/* COS17_R10_W1A_CAM_REQ_MGR_DEBUG_FIX */",
        "cam_req_mgr_debug.c NULL/sparse-links/scnprintf/locking and debugfs IS_ERR_OR_NULL fixes",
        [
            (
                "\tmutex_lock(&core_dev->crm_lock);\n"
                "\n"
                "\tif (!list_empty(&core_dev->session_head)) {\n"
                "\t\tlist_for_each_entry(session,\n"
                "\t\t\t&core_dev->session_head, entry) {\n"
                "\t\t\tsession->force_err_recovery = val;",
                "\tif (!core_dev) /* COS17_R10_W1A_CAM_REQ_MGR_DEBUG_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&core_dev->crm_lock);\n"
                "\n"
                "\tif (!list_empty(&core_dev->session_head)) {\n"
                "\t\tlist_for_each_entry(session,\n"
                "\t\t\t&core_dev->session_head, entry) {\n"
                "\t\t\tsession->force_err_recovery = val;",
            ),
            (
                "\tmutex_lock(&core_dev->crm_lock);\n"
                "\n"
                "\tif (!list_empty(&core_dev->session_head)) {\n"
                "\t\tsession = list_first_entry(&core_dev->session_head,",
                "\tif (!core_dev || !val)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t*val = 0;\n"
                "\tmutex_lock(&core_dev->crm_lock);\n"
                "\n"
                "\tif (!list_empty(&core_dev->session_head)) {\n"
                "\t\tsession = list_first_entry(&core_dev->session_head,",
            ),
            (
                "\tint i;\n"
                "\tchar *out_buffer = sess_info_buffer;\n"
                "\tchar line_buffer[MAX_SESS_INFO_LINE_BUFF_LEN] = {0};\n"
                "\tstruct cam_req_mgr_core_device *core_dev =\n"
                "\t\t(struct cam_req_mgr_core_device *) t_file->private_data;\n"
                "\tstruct cam_req_mgr_core_session *session;\n"
                "\n"
                "\tmemset(out_buffer, 0, MAX_SESS_INFO_LINE_BUFF_LEN);\n"
                "\n"
                "\tmutex_lock(&core_dev->crm_lock);\n"
                "\n"
                "\tif (!list_empty(&core_dev->session_head)) {\n"
                "\t\tlist_for_each_entry(session,\n"
                "\t\t\t&core_dev->session_head, entry) {\n"
                "\t\t\tsnprintf(line_buffer, sizeof(line_buffer),\n"
                "\t\t\t\t\"session_hdl = %x \\t\"\n"
                "\t\t\t\t\"num_links = %d\\n\",\n"
                "\t\t\t\tsession->session_hdl, session->num_links);\n"
                "\t\t\tstrlcat(out_buffer, line_buffer,\n"
                "\t\t\t\tsizeof(sess_info_buffer));\n"
                "\t\t\tfor (i = 0; i < session->num_links; i++) {\n"
                "\t\t\t\tsnprintf(line_buffer, sizeof(line_buffer),\n"
                "\t\t\t\t\t\"link_hdl[%d] = 0x%x, num_devs connected = %d\\n\",\n"
                "\t\t\t\t\ti, session->links[i]->link_hdl,\n"
                "\t\t\t\t\tsession->links[i]->num_devs);\n"
                "\t\t\t\tstrlcat(out_buffer, line_buffer,\n"
                "\t\t\t\t\tsizeof(sess_info_buffer));\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tmutex_unlock(&core_dev->crm_lock);\n"
                "\n"
                "\treturn simple_read_from_buffer(t_char, t_size_t,\n"
                "\t\tt_loff_t, out_buffer, strlen(out_buffer));",
                "\tint i;\n"
                "\tsize_t pos = 0;\n"
                "\tssize_t ret;\n"
                "\tchar *out_buffer = sess_info_buffer;\n"
                "\tstruct cam_req_mgr_core_device *core_dev =\n"
                "\t\t(struct cam_req_mgr_core_device *) t_file->private_data;\n"
                "\tstruct cam_req_mgr_core_session *session;\n"
                "\n"
                "\tif (!core_dev)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&core_dev->crm_lock);\n"
                "\tmemset(out_buffer, 0, MAX_SESS_INFO_LINE_BUFF_LEN);\n"
                "\n"
                "\tif (!list_empty(&core_dev->session_head)) {\n"
                "\t\tlist_for_each_entry(session,\n"
                "\t\t\t&core_dev->session_head, entry) {\n"
                "\t\t\tpos += scnprintf(out_buffer + pos,\n"
                "\t\t\t\tsizeof(sess_info_buffer) - pos,\n"
                "\t\t\t\t\"session_hdl = %x \\tnum_links = %u\\n\",\n"
                "\t\t\t\tsession->session_hdl, session->num_links);\n"
                "\t\t\tfor (i = 0; i < MAXIMUM_LINKS_PER_SESSION; i++) {\n"
                "\t\t\t\tif (!session->links[i])\n"
                "\t\t\t\t\tcontinue;\n"
                "\t\t\t\tpos += scnprintf(out_buffer + pos,\n"
                "\t\t\t\t\tsizeof(sess_info_buffer) - pos,\n"
                "\t\t\t\t\t\"link_hdl[%d] = 0x%x, num_devs connected = %d\\n\",\n"
                "\t\t\t\t\ti, session->links[i]->link_hdl,\n"
                "\t\t\t\t\tsession->links[i]->num_devs);\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tret = simple_read_from_buffer(t_char, t_size_t,\n"
                "\t\tt_loff_t, out_buffer, pos);\n"
                "\tmutex_unlock(&core_dev->crm_lock);\n"
                "\n"
                "\treturn ret;",
            ),
            (
                "static ssize_t session_info_write(struct file *t_file,\n"
                "\tconst char *t_char, size_t t_size_t, loff_t *t_loff_t)\n"
                "{\n"
                "\tmemset(sess_info_buffer, 0, MAX_SESS_INFO_LINE_BUFF_LEN);\n"
                "\n"
                "\treturn 0;\n"
                "}",
                "static ssize_t session_info_write(struct file *t_file,\n"
                "\tconst char *t_char, size_t t_size_t, loff_t *t_loff_t)\n"
                "{\n"
                "\tstruct cam_req_mgr_core_device *core_dev =\n"
                "\t\t(struct cam_req_mgr_core_device *)t_file->private_data;\n"
                "\n"
                "\tif (!core_dev)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&core_dev->crm_lock);\n"
                "\tmemset(sess_info_buffer, 0, MAX_SESS_INFO_LINE_BUFF_LEN);\n"
                "\tmutex_unlock(&core_dev->crm_lock);\n"
                "\n"
                "\treturn 0;\n"
                "}",
            ),
            (
                "\tdbgfileptr = debugfs_create_dir(\"cam_req_mgr\", NULL);\n"
                "\tif (!dbgfileptr) {\n"
                "\t\tCAM_ERR(CAM_MEM,\"DebugFS could not create directory!\");\n"
                "\t\trc = -ENOENT;\n"
                "\t\tgoto end;\n"
                "\t}",
                "\tdbgfileptr = debugfs_create_dir(\"cam_req_mgr\", NULL);\n"
                "\tif (IS_ERR_OR_NULL(dbgfileptr)) {\n"
                "\t\tif (IS_ERR(dbgfileptr) && PTR_ERR(dbgfileptr) == -ENODEV) {\n"
                "\t\t\tCAM_WARN(CAM_MEM, \"DebugFS not enabled in kernel!\");\n"
                "\t\t} else {\n"
                "\t\t\tCAM_ERR(CAM_MEM, \"DebugFS could not create directory!\");\n"
                "\t\t\trc = dbgfileptr ? PTR_ERR(dbgfileptr) : -ENOENT;\n"
                "\t\t}\n"
                "\t\tgoto end;\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 8. techpack/camera/drivers/cam_req_mgr/cam_req_mgr_dev.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_req_mgr/cam_req_mgr_dev.c",
        "/* COS17_R10_W1A_CAM_REQ_MGR_DEV_FIX */",
        "cam_req_mgr_dev.c UAF/list_del/ioctl rollback/stack init/poll/cleanup ordering fixes",
        [
            (
                "static void cam_media_device_cleanup(void)\n"
                "{\n"
                "\tmedia_device_unregister(g_dev.v4l2_dev->mdev);",
                "static void cam_media_device_cleanup(void)\n"
                "{\n"
                "\tif (!g_dev.v4l2_dev || !g_dev.v4l2_dev->mdev) /* COS17_R10_W1A_CAM_REQ_MGR_DEV_FIX */\n"
                "\t\treturn;\n"
                "\tmedia_device_unregister(g_dev.v4l2_dev->mdev);",
            ),
            (
                "static void cam_v4l2_device_cleanup(void)\n"
                "{\n"
                "\tv4l2_device_unregister(g_dev.v4l2_dev);",
                "static void cam_v4l2_device_cleanup(void)\n"
                "{\n"
                "\tif (!g_dev.v4l2_dev)\n"
                "\t\treturn;\n"
                "\tv4l2_device_unregister(g_dev.v4l2_dev);",
            ),
            (
                "mem_mgr_init_fail:\n"
                "\tv4l2_fh_release(filep);",
                "mem_mgr_init_fail:\n"
                "\tspin_lock_bh(&g_dev.cam_eventq_lock);\n"
                "\tg_dev.cam_eventq = NULL;\n"
                "\tspin_unlock_bh(&g_dev.cam_eventq_lock);\n"
                "\tv4l2_fh_release(filep);",
            ),
            (
                "\tif (!eventq)\n"
                "\t\treturn -EINVAL;",
                "\tif (!eventq)\n"
                "\t\treturn 0;",
            ),
            (
                "\tstruct v4l2_fh *vfh = filep->private_data;\n"
                "\tstruct v4l2_subdev_fh *subdev_fh = to_v4l2_subdev_fh(vfh);\n"
                "\n"
                "\tCAM_WARN(CAM_CRM,",
                "\tstruct v4l2_fh *vfh = filep->private_data;\n"
                "\tstruct v4l2_subdev_fh *subdev_fh;\n"
                "\n"
                "\tif (!vfh)\n"
                "\t\treturn -EINVAL;\n"
                "\tsubdev_fh = to_v4l2_subdev_fh(vfh);\n"
                "\n"
                "\tCAM_WARN(CAM_CRM,",
            ),
            (
                "\tg_dev.read_active_dev_id_hdls = 0;\n"
                "\tv4l2_fh_release(filep);\n"
                "\n"
                "\tspin_lock_bh(&g_dev.cam_eventq_lock);\n"
                "\tg_dev.cam_eventq = NULL;\n"
                "\tspin_unlock_bh(&g_dev.cam_eventq_lock);",
                "\tg_dev.read_active_dev_id_hdls = 0;\n"
                "\tspin_lock_bh(&g_dev.cam_eventq_lock);\n"
                "\tg_dev.cam_eventq = NULL;\n"
                "\tspin_unlock_bh(&g_dev.cam_eventq_lock);\n"
                "\n"
                "\tv4l2_fh_release(filep);",
            ),
            (
                "\t\trc = cam_req_mgr_create_session(&ses_info);\n"
                "\t\tif (!rc)\n"
                "\t\t\tif (copy_to_user(\n"
                "\t\t\t\tu64_to_user_ptr(k_ioctl->handle),\n"
                "\t\t\t\t&ses_info,\n"
                "\t\t\t\tsizeof(struct cam_req_mgr_session_info)))\n"
                "\t\t\t\trc = -EFAULT;",
                "\t\trc = cam_req_mgr_create_session(&ses_info);\n"
                "\t\tif (!rc) {\n"
                "\t\t\tif (copy_to_user(\n"
                "\t\t\t\tu64_to_user_ptr(k_ioctl->handle),\n"
                "\t\t\t\t&ses_info,\n"
                "\t\t\t\tsizeof(struct cam_req_mgr_session_info))) {\n"
                "\t\t\t\tcam_req_mgr_destroy_session(&ses_info, false);\n"
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t}\n"
                "\t\t}",
            ),
            (
                "\t\trc = cam_req_mgr_link(&ver_info);\n"
                "\t\tif (!rc)\n"
                "\t\t\tif (copy_to_user(\n"
                "\t\t\t\tu64_to_user_ptr(k_ioctl->handle),\n"
                "\t\t\t\t&ver_info.u.link_info_v1,\n"
                "\t\t\t\tsizeof(struct cam_req_mgr_link_info)))\n"
                "\t\t\t\trc = -EFAULT;",
                "\t\trc = cam_req_mgr_link(&ver_info);\n"
                "\t\tif (!rc) {\n"
                "\t\t\tif (copy_to_user(\n"
                "\t\t\t\tu64_to_user_ptr(k_ioctl->handle),\n"
                "\t\t\t\t&ver_info.u.link_info_v1,\n"
                "\t\t\t\tsizeof(struct cam_req_mgr_link_info))) {\n"
                "\t\t\t\tstruct cam_req_mgr_unlink_info unlink_info = {\n"
                "\t\t\t\t\t.session_hdl = ver_info.u.link_info_v1.session_hdl,\n"
                "\t\t\t\t\t.link_hdl = ver_info.u.link_info_v1.link_hdl,\n"
                "\t\t\t\t};\n"
                "\n"
                "\t\t\t\tcam_req_mgr_unlink(&unlink_info);\n"
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t}\n"
                "\t\t}",
            ),
            (
                "\t\trc = cam_req_mgr_link_v2(&ver_info);\n"
                "\t\tif (!rc)\n"
                "\t\t\tif (copy_to_user(\n"
                "\t\t\t\tu64_to_user_ptr(k_ioctl->handle),\n"
                "\t\t\t\t&ver_info.u.link_info_v2,\n"
                "\t\t\t\tsizeof(struct cam_req_mgr_link_info_v2)))\n"
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t}",
                "\t\trc = cam_req_mgr_link_v2(&ver_info);\n"
                "\t\tif (!rc) {\n"
                "\t\t\tif (copy_to_user(\n"
                "\t\t\t\tu64_to_user_ptr(k_ioctl->handle),\n"
                "\t\t\t\t&ver_info.u.link_info_v2,\n"
                "\t\t\t\tsizeof(struct cam_req_mgr_link_info_v2))) {\n"
                "\t\t\t\tstruct cam_req_mgr_unlink_info unlink_info = {\n"
                "\t\t\t\t\t.session_hdl = ver_info.u.link_info_v2.session_hdl,\n"
                "\t\t\t\t\t.link_hdl = ver_info.u.link_info_v2.link_hdl,\n"
                "\t\t\t\t};\n"
                "\n"
                "\t\t\t\tcam_req_mgr_unlink(&unlink_info);\n"
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\t}",
            ),
            (
                "\t\trc = cam_mem_mgr_alloc_and_map(&cmd);\n"
                "\t\tif (!rc)\n"
                "\t\t\tif (copy_to_user(\n"
                "\t\t\t\tu64_to_user_ptr(k_ioctl->handle),\n"
                "\t\t\t\t&cmd, sizeof(struct cam_mem_mgr_alloc_cmd))) {\n"
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}",
                "\t\trc = cam_mem_mgr_alloc_and_map(&cmd);\n"
                "\t\tif (!rc) {\n"
                "\t\t\tif (copy_to_user(\n"
                "\t\t\t\tu64_to_user_ptr(k_ioctl->handle),\n"
                "\t\t\t\t&cmd, sizeof(struct cam_mem_mgr_alloc_cmd))) {\n"
                "\t\t\t\tstruct cam_mem_mgr_release_cmd rel_cmd = {\n"
                "\t\t\t\t\t.buf_handle = cmd.out.buf_handle,\n"
                "\t\t\t\t};\n"
                "\n"
                "\t\t\t\tcam_mem_mgr_release(&rel_cmd);\n"
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}",
            ),
            (
                "\t\trc = cam_mem_mgr_map(&cmd);\n"
                "\t\tif (!rc)\n"
                "\t\t\tif (copy_to_user(\n"
                "\t\t\t\tu64_to_user_ptr(k_ioctl->handle),\n"
                "\t\t\t\t&cmd, sizeof(struct cam_mem_mgr_map_cmd))) {\n"
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}",
                "\t\trc = cam_mem_mgr_map(&cmd);\n"
                "\t\tif (!rc) {\n"
                "\t\t\tif (copy_to_user(\n"
                "\t\t\t\tu64_to_user_ptr(k_ioctl->handle),\n"
                "\t\t\t\t&cmd, sizeof(struct cam_mem_mgr_map_cmd))) {\n"
                "\t\t\t\tstruct cam_mem_mgr_release_cmd rel_cmd = {\n"
                "\t\t\t\t\t.buf_handle = cmd.out.buf_handle,\n"
                "\t\t\t\t};\n"
                "\n"
                "\t\t\t\tcam_mem_mgr_release(&rel_cmd);\n"
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}",
            ),
            (
                "\tif (!msg)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tevent.id = id;",
                "\tif (!msg || !g_dev.video)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmemset(&event, 0, sizeof(event));\n"
                "\tevent.id = id;",
            ),
            (
                "void cam_video_device_cleanup(void)\n"
                "{\n"
                "\tmedia_entity_cleanup(&g_dev.video->entity);",
                "void cam_video_device_cleanup(void)\n"
                "{\n"
                "\tif (!g_dev.video)\n"
                "\t\treturn;\n"
                "\tmedia_entity_cleanup(&g_dev.video->entity);",
            ),
            (
                "\tstruct cam_subdev *csd = NULL;\n"
                "\n"
                "\tlist_for_each_entry(sd, &g_dev.v4l2_dev->subdevs, list) {",
                "\tstruct cam_subdev *csd = NULL;\n"
                "\n"
                "\tif (!g_dev.v4l2_dev)\n"
                "\t\treturn;\n"
                "\n"
                "\tlist_for_each_entry(sd, &g_dev.v4l2_dev->subdevs, list) {",
            ),
            (
                "\trc = v4l2_device_register_subdev(g_dev.v4l2_dev, sd);\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_CRM, \"register subdev failed\");\n"
                "\t\tgoto reg_fail;\n"
                "\t}\n"
                "\n"
                "\trc = v4l2_device_register_subdev_nodes(g_dev.v4l2_dev);\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_CRM, \"Failed to register subdev node: %s, rc: %d\",\n"
                "\t\t\tsd->name, rc);\n"
                "\t\tgoto reg_fail;\n"
                "\t}",
                "\trc = v4l2_device_register_subdev(g_dev.v4l2_dev, sd);\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_CRM, \"register subdev failed\");\n"
                "\t\tlist_del_init(&csd->list);\n"
                "\t\tgoto reg_fail;\n"
                "\t}\n"
                "\n"
                "\trc = v4l2_device_register_subdev_nodes(g_dev.v4l2_dev);\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_CRM, \"Failed to register subdev node: %s, rc: %d\",\n"
                "\t\t\tsd->name, rc);\n"
                "\t\tv4l2_device_unregister_subdev(sd);\n"
                "\t\tlist_del_init(&csd->list);\n"
                "\t\tgoto reg_fail;\n"
                "\t}",
            ),
            (
                "int cam_unregister_subdev(struct cam_subdev *csd)\n"
                "{\n"
                "\tif (!g_dev.state) {\n"
                "\t\tCAM_ERR(CAM_CRM, \"camera root device not ready yet\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&g_dev.dev_lock);\n"
                "\tv4l2_device_unregister_subdev(&csd->sd);\n"
                "\tg_dev.count--;\n"
                "\tmutex_unlock(&g_dev.dev_lock);\n"
                "\n"
                "\treturn 0;\n"
                "}",
                "int cam_unregister_subdev(struct cam_subdev *csd)\n"
                "{\n"
                "\tif (!g_dev.state) {\n"
                "\t\tCAM_ERR(CAM_CRM, \"camera root device not ready yet\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\tif (!csd)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&g_dev.dev_lock);\n"
                "\tif (csd->list.next && csd->list.prev)\n"
                "\t\tlist_del_init(&csd->list);\n"
                "\tv4l2_device_unregister_subdev(&csd->sd);\n"
                "\tg_dev.count--;\n"
                "\tmutex_unlock(&g_dev.dev_lock);\n"
                "\n"
                "\treturn 0;\n"
                "}",
            ),
            (
                "sysfs_fail:\n"
                "\tsysfs_remove_file(&dev->kobj, &camera_debug_sysfs_attr.attr);\n"
                "req_mgr_device_deinit:\n"
                "\tcam_req_mgr_core_device_deinit();\n"
                "req_mgr_core_fail:\n"
                "\tcam_req_mgr_util_deinit();\n"
                "req_mgr_util_fail:\n"
                "\tmutex_destroy(&g_dev.dev_lock);\n"
                "\tmutex_destroy(&g_dev.cam_lock);\n"
                "\tcam_video_device_cleanup();\n"
                "video_setup_fail:\n"
                "\tcam_media_device_cleanup();\n"
                "media_setup_fail:\n"
                "\tcam_v4l2_device_cleanup();\n"
                "\tg_dev.state = false;\n"
                "\treturn rc;\n"
                "}\n"
                "\n"
                "static void cam_req_mgr_component_master_unbind(struct device *dev)\n"
                "{\n"
                "\t/* Unbinding all slave components first */\n"
                "\tcomponent_unbind_all(dev, NULL);\n"
                "\n"
                "\t/* Now proceed with unbinding master */\n"
                "\tsysfs_remove_file(&dev->kobj, &camera_debug_sysfs_attr.attr);\n"
                "\tcam_req_mgr_core_device_deinit();\n"
                "\tcam_req_mgr_util_deinit();\n"
                "\tcam_media_device_cleanup();\n"
                "\tcam_video_device_cleanup();\n"
                "\tcam_v4l2_device_cleanup();\n"
                "\tmutex_destroy(&g_dev.dev_lock);\n"
                "\tg_dev.state = false;\n"
                "}",
                "sysfs_fail:\n"
                "\tcomponent_unbind_all(dev, NULL);\n"
                "req_mgr_device_deinit:\n"
                "\tg_dev.state = false;\n"
                "\tcam_req_mgr_core_device_deinit();\n"
                "\tif (g_cam_req_mgr_timer_cachep) {\n"
                "\t\tkmem_cache_destroy(g_cam_req_mgr_timer_cachep);\n"
                "\t\tg_cam_req_mgr_timer_cachep = NULL;\n"
                "\t}\n"
                "req_mgr_core_fail:\n"
                "\tcam_req_mgr_util_deinit();\n"
                "req_mgr_util_fail:\n"
                "\tmutex_destroy(&g_dev.dev_lock);\n"
                "\tmutex_destroy(&g_dev.cam_lock);\n"
                "\tcam_video_device_cleanup();\n"
                "video_setup_fail:\n"
                "\tcam_media_device_cleanup();\n"
                "media_setup_fail:\n"
                "\tcam_v4l2_device_cleanup();\n"
                "\tg_dev.state = false;\n"
                "\treturn rc;\n"
                "}\n"
                "\n"
                "static void cam_req_mgr_component_master_unbind(struct device *dev)\n"
                "{\n"
                "\t/* Unbinding all slave components first */\n"
                "\tcomponent_unbind_all(dev, NULL);\n"
                "\n"
                "\t/* Now proceed with unbinding master */\n"
                "\tg_dev.state = false;\n"
                "\tsysfs_remove_file(&dev->kobj, &camera_debug_sysfs_attr.attr);\n"
                "\tcam_req_mgr_core_device_deinit();\n"
                "\tif (g_cam_req_mgr_timer_cachep) {\n"
                "\t\tkmem_cache_destroy(g_cam_req_mgr_timer_cachep);\n"
                "\t\tg_cam_req_mgr_timer_cachep = NULL;\n"
                "\t}\n"
                "\tcam_req_mgr_util_deinit();\n"
                "\tcam_video_device_cleanup();\n"
                "\tcam_media_device_cleanup();\n"
                "\tcam_v4l2_device_cleanup();\n"
                "\tmutex_destroy(&g_dev.dev_lock);\n"
                "\tmutex_destroy(&g_dev.cam_lock);\n"
                "}",
            ),
        ],
    )

    # =========================================================================
    # 9. techpack/camera/drivers/cam_req_mgr/cam_req_mgr_timer.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_req_mgr/cam_req_mgr_timer.c",
        "/* COS17_R10_W1A_CAM_REQ_MGR_TIMER_FIX */",
        "cam_req_mgr_timer.c NULL pointer and negative expires guards",
        [
            (
                "\tif (!crm_timer)\n"
                "\t\treturn;\n"
                "\tCAM_DBG(CAM_CRM, \"Starting timer to fire in %d ms. (jiffies=%lu)\\n\",",
                "\tif (!crm_timer || crm_timer->expires < 0) /* COS17_R10_W1A_CAM_REQ_MGR_TIMER_FIX */\n"
                "\t\treturn;\n"
                "\tCAM_DBG(CAM_CRM, \"Starting timer to fire in %d ms. (jiffies=%lu)\\n\",",
            ),
            (
                "\tif (crm_timer) {\n"
                "\t\tcrm_timer->expires = expires;\n"
                "\t\tcrm_timer_reset(crm_timer);\n"
                "\t}",
                "\tif (crm_timer) {\n"
                "\t\tcrm_timer->expires = (expires < 0) ? 0 : expires;\n"
                "\t\tcrm_timer_reset(crm_timer);\n"
                "\t}",
            ),
            (
                "\tCAM_DBG(CAM_CRM, \"init timer %d %pK\", expires, *timer);\n"
                "\tif (*timer == NULL) {",
                "\tif (!timer)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tCAM_DBG(CAM_CRM, \"init timer %d %pK\", expires, *timer);\n"
                "\tif (*timer == NULL) {",
            ),
            (
                "\t\tcrm_timer->expires = expires;\n"
                "\t\tcrm_timer->parent = parent;",
                "\t\tcrm_timer->expires = (expires < 0) ? 0 : expires;\n"
                "\t\tcrm_timer->parent = parent;",
            ),
            (
                "void crm_timer_exit(struct cam_req_mgr_timer **crm_timer)\n"
                "{\n"
                "\tCAM_DBG(CAM_CRM, \"destroy timer %pK @ %pK\", *crm_timer, crm_timer);",
                "void crm_timer_exit(struct cam_req_mgr_timer **crm_timer)\n"
                "{\n"
                "\tif (!crm_timer)\n"
                "\t\treturn;\n"
                "\tCAM_DBG(CAM_CRM, \"destroy timer %pK @ %pK\", *crm_timer, crm_timer);",
            ),
        ],
    )

    # =========================================================================
    # 10. techpack/camera/drivers/cam_req_mgr/cam_req_mgr_util.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_req_mgr/cam_req_mgr_util.c",
        "/* COS17_R10_W1A_CAM_REQ_MGR_UTIL_FIX */",
        "cam_req_mgr_util.c remove static local, NULL guards, and hdl_tbl locking fixes",
        [
            (
                "\tstatic struct cam_req_mgr_util_hdl_tbl *hdl_tbl_local;",
                "\tstruct cam_req_mgr_util_hdl_tbl *hdl_tbl_local; /* COS17_R10_W1A_CAM_REQ_MGR_UTIL_FIX */",
            ),
            (
                "\tbool crm_active;\n"
                "\n"
                "\tcrm_active = cam_req_mgr_is_open(CAM_CRM);",
                "\tbool crm_active;\n"
                "\n"
                "\tif (!hdl_data)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tcrm_active = cam_req_mgr_is_open(CAM_CRM);",
            ),
            (
                "int32_t cam_get_dev_handle_info(uint64_t handle,\n"
                "\tstruct cam_context **ctx, int32_t dev_index)\n"
                "{\n"
                "\tint32_t idx;\n"
                "\tstruct v4l2_subdev *sd = (struct v4l2_subdev *)handle;\n"
                "\n"
                "\tfor (idx = dev_index + 1; idx < CAM_REQ_MGR_MAX_HANDLES_V2; idx++) {\n"
                "\t\tif (hdl_tbl->hdl[idx].state == HDL_ACTIVE) {\n"
                "\t\t\t*ctx = (struct cam_context *)cam_get_device_priv(\n"
                "\t\t\t\t\thdl_tbl->hdl[idx].hdl_value);\n"
                "\t\t\tif ((*ctx) && !strcmp(sd->name, (*ctx)->dev_name))\n"
                "\t\t\t\treturn idx;\n"
                "\t\t}\n"
                "\t}\n"
                "\t*ctx = NULL;\n"
                "\treturn CAM_REQ_MGR_MAX_HANDLES_V2;\n"
                "}\n"
                "\n"
                "uint64_t cam_get_dev_handle_status(void)\n"
                "{\n"
                "\tint32_t idx;\n"
                "\tuint64_t active_dev_hdls = 0;\n"
                "\n"
                "\tfor (idx = 0; idx < CAM_REQ_MGR_MAX_HANDLES_V2; idx++)\n"
                "\t\tif (hdl_tbl->hdl[idx].state == HDL_ACTIVE)\n"
                "\t\t\tactive_dev_hdls |= hdl_tbl->hdl[idx].dev_id;\n"
                "\n"
                "\treturn active_dev_hdls;\n"
                "}",
                "int32_t cam_get_dev_handle_info(uint64_t handle,\n"
                "\tstruct cam_context **ctx, int32_t dev_index)\n"
                "{\n"
                "\tint32_t idx;\n"
                "\tstruct v4l2_subdev *sd = (struct v4l2_subdev *)handle;\n"
                "\n"
                "\tif (!ctx || !sd || dev_index < -1) {\n"
                "\t\tif (ctx)\n"
                "\t\t\t*ctx = NULL;\n"
                "\t\treturn CAM_REQ_MGR_MAX_HANDLES_V2;\n"
                "\t}\n"
                "\n"
                "\tspin_lock_bh(&hdl_tbl_lock);\n"
                "\tif (!hdl_tbl) {\n"
                "\t\tspin_unlock_bh(&hdl_tbl_lock);\n"
                "\t\t*ctx = NULL;\n"
                "\t\treturn CAM_REQ_MGR_MAX_HANDLES_V2;\n"
                "\t}\n"
                "\n"
                "\tfor (idx = dev_index + 1; idx < CAM_REQ_MGR_MAX_HANDLES_V2; idx++) {\n"
                "\t\tif (hdl_tbl->hdl[idx].state == HDL_ACTIVE &&\n"
                "\t\t\thdl_tbl->hdl[idx].type == HDL_TYPE_DEV) {\n"
                "\t\t\t*ctx = (struct cam_context *)hdl_tbl->hdl[idx].priv;\n"
                "\t\t\tif ((*ctx) && !strcmp(sd->name, (*ctx)->dev_name)) {\n"
                "\t\t\t\tspin_unlock_bh(&hdl_tbl_lock);\n"
                "\t\t\t\treturn idx;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\tspin_unlock_bh(&hdl_tbl_lock);\n"
                "\t*ctx = NULL;\n"
                "\treturn CAM_REQ_MGR_MAX_HANDLES_V2;\n"
                "}\n"
                "\n"
                "uint64_t cam_get_dev_handle_status(void)\n"
                "{\n"
                "\tint32_t idx;\n"
                "\tuint64_t active_dev_hdls = 0;\n"
                "\n"
                "\tspin_lock_bh(&hdl_tbl_lock);\n"
                "\tif (!hdl_tbl) {\n"
                "\t\tspin_unlock_bh(&hdl_tbl_lock);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tfor (idx = 0; idx < CAM_REQ_MGR_MAX_HANDLES_V2; idx++)\n"
                "\t\tif (hdl_tbl->hdl[idx].state == HDL_ACTIVE)\n"
                "\t\t\tactive_dev_hdls |= hdl_tbl->hdl[idx].dev_id;\n"
                "\tspin_unlock_bh(&hdl_tbl_lock);\n"
                "\n"
                "\treturn active_dev_hdls;\n"
                "}",
            ),
            (
                "int32_t cam_create_link_hdl(struct cam_create_dev_hdl *hdl_data)\n"
                "{\n"
                "\tint idx;\n"
                "\tint rand = 0;\n"
                "\tint32_t handle;\n"
                "\n"
                "\tspin_lock_bh(&hdl_tbl_lock);",
                "int32_t cam_create_link_hdl(struct cam_create_dev_hdl *hdl_data)\n"
                "{\n"
                "\tint idx;\n"
                "\tint rand = 0;\n"
                "\tint32_t handle;\n"
                "\n"
                "\tif (!hdl_data)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tspin_lock_bh(&hdl_tbl_lock);",
            ),
        ],
    )

    # =========================================================================
    # 11. techpack/camera/drivers/cam_req_mgr/cam_req_mgr_workq.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_req_mgr/cam_req_mgr_workq.c",
        "/* COS17_R10_W1A_CAM_REQ_MGR_WORKQ_FIX */",
        "cam_req_mgr_workq.c enqueue ts ordering, create/destroy guards and workqueue leak fix",
        [
            (
                "\tqueue_work(workq->job, &workq->work);\n"
                "\tworkq->workq_scheduled_ts = ktime_get();",
                "\tworkq->workq_scheduled_ts = ktime_get(); /* COS17_R10_W1A_CAM_REQ_MGR_WORKQ_FIX */\n"
                "\tqueue_work(workq->job, &workq->work);",
            ),
            (
                "\tchar buf[128] = \"crm_workq-\";\n"
                "\n"
                "\tif (!*workq) {",
                "\tchar buf[128] = \"crm_workq-\";\n"
                "\n"
                "\tif (!workq || !name || !func || num_tasks <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!*workq) {",
            ),
            (
                "\t\tif (!crm_workq->task.pool) {\n"
                "\t\t\tCAM_WARN(CAM_CRM, \"Insufficient memory %zu\",\n"
                "\t\t\t\tsizeof(struct crm_workq_task) *\n"
                "\t\t\t\tcrm_workq->task.num_task);\n"
                "\t\t\tkfree(crm_workq);\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}",
                "\t\tif (!crm_workq->task.pool) {\n"
                "\t\t\tCAM_WARN(CAM_CRM, \"Insufficient memory %zu\",\n"
                "\t\t\t\tsizeof(struct crm_workq_task) *\n"
                "\t\t\t\tcrm_workq->task.num_task);\n"
                "\t\t\tdestroy_workqueue(crm_workq->job);\n"
                "\t\t\tkfree(crm_workq);\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}",
            ),
            (
                "\tCAM_DBG(CAM_CRM, \"destroy workque %pK\", crm_workq);\n"
                "\tif (*crm_workq) {",
                "\tif (!crm_workq)\n"
                "\t\treturn;\n"
                "\tCAM_DBG(CAM_CRM, \"destroy workque %pK\", crm_workq);\n"
                "\tif (*crm_workq) {",
            ),
            (
                "\t\t/* Destroy workq payload data */\n"
                "\t\tkfree((*crm_workq)->task.pool[0].payload);\n"
                "\t\t(*crm_workq)->task.pool[0].payload = NULL;",
                "\t\t/* Destroy workq payload data */\n"
                "\t\tif ((*crm_workq)->task.pool &&\n"
                "\t\t\t(*crm_workq)->task.num_task > 0) {\n"
                "\t\t\tkfree((*crm_workq)->task.pool[0].payload);\n"
                "\t\t\t(*crm_workq)->task.pool[0].payload = NULL;\n"
                "\t\t}",
            ),
        ],
    )

    # =========================================================================
    # 12. techpack/camera/drivers/cam_sync/cam_sync.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sync/cam_sync.c",
        "/* COS17_R10_W1A_CAM_SYNC_FIX */",
        "cam_sync.c NULL sync_dev/work_queue guards, refcount underflow, parent bounds, ioctl rollback, unbind order",
        [
            (
                "int cam_sync_create(int32_t *sync_obj, const char *name)\n"
                "{\n"
                "\tint rc;\n"
                "\tlong idx;\n"
                "\tbool bit;\n"
                "\n"
                "\tdo {",
                "int cam_sync_create(int32_t *sync_obj, const char *name)\n"
                "{\n"
                "\tint rc;\n"
                "\tlong idx;\n"
                "\tbool bit;\n"
                "\n"
                "\tif (!sync_dev || !sync_obj) /* COS17_R10_W1A_CAM_SYNC_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdo {",
            ),
            (
                "\tif (sync_obj >= CAM_SYNC_MAX_OBJS || sync_obj <= 0 || !cb_func)\n"
                "\t\treturn -EINVAL;",
                "\tif (!sync_dev || sync_obj >= CAM_SYNC_MAX_OBJS || sync_obj <= 0 || !cb_func)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\t\t\tsync_cb->workq_scheduled_ts = ktime_get();\n"
                "\t\t\tqueue_work(sync_dev->work_queue,\n"
                "\t\t\t\t&sync_cb->cb_dispatch_work);\n"
                "\t\t\tspin_unlock_bh(&sync_dev->row_spinlocks[sync_obj]);",
                "\t\t\tif (!sync_dev->work_queue) {\n"
                "\t\t\t\tspin_unlock_bh(&sync_dev->row_spinlocks[sync_obj]);\n"
                "\t\t\t\tkfree(sync_cb);\n"
                "\t\t\t\treturn -ENODEV;\n"
                "\t\t\t}\n"
                "\t\t\tsync_cb->workq_scheduled_ts = ktime_get();\n"
                "\t\t\tqueue_work(sync_dev->work_queue,\n"
                "\t\t\t\t&sync_cb->cb_dispatch_work);\n"
                "\t\t\tspin_unlock_bh(&sync_dev->row_spinlocks[sync_obj]);",
            ),
            (
                "\tif (sync_obj >= CAM_SYNC_MAX_OBJS || sync_obj <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tspin_lock_bh(&sync_dev->row_spinlocks[sync_obj]);\n"
                "\trow = sync_dev->sync_table + sync_obj;\n"
                "\n"
                "\tif (row->state == CAM_SYNC_STATE_INVALID) {\n"
                "\t\tCAM_ERR(CAM_SYNC,\n"
                "\t\t\t\"Error: accessing an uninitialized sync obj = %d\",",
                "\tif (!sync_dev || sync_obj >= CAM_SYNC_MAX_OBJS || sync_obj <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tspin_lock_bh(&sync_dev->row_spinlocks[sync_obj]);\n"
                "\trow = sync_dev->sync_table + sync_obj;\n"
                "\n"
                "\tif (row->state == CAM_SYNC_STATE_INVALID) {\n"
                "\t\tCAM_ERR(CAM_SYNC,\n"
                "\t\t\t\"Error: accessing an uninitialized sync obj = %d\",",
            ),
            (
                "\tint rc = 0;\n"
                "\n"
                "\tif (sync_obj >= CAM_SYNC_MAX_OBJS || sync_obj <= 0) {",
                "\tint rc = 0;\n"
                "\tint ref_rem;\n"
                "\n"
                "\tif (!sync_dev)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tif (sync_obj >= CAM_SYNC_MAX_OBJS || sync_obj <= 0) {",
            ),
            (
                "\tif (!atomic_dec_and_test(&row->ref_cnt)) {\n"
                "\t\tspin_unlock_bh(&sync_dev->row_spinlocks[sync_obj]);\n"
                "\t\treturn 0;\n"
                "\t}",
                "\tref_rem = atomic_dec_if_positive(&row->ref_cnt);\n"
                "\tif (ref_rem > 0) {\n"
                "\t\tspin_unlock_bh(&sync_dev->row_spinlocks[sync_obj]);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tif (ref_rem < 0) {\n"
                "\t\tspin_unlock_bh(&sync_dev->row_spinlocks[sync_obj]);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
            ),
            (
                "\tlist_for_each_entry_safe(parent_info,\n"
                "\t\ttemp_parent_info,\n"
                "\t\t&parents_list,\n"
                "\t\tlist) {\n"
                "\t\tparent_row = sync_dev->sync_table + parent_info->sync_id;\n"
                "\t\tspin_lock_bh(&sync_dev->row_spinlocks[parent_info->sync_id]);\n"
                "\t\tparent_row->remaining--;\n"
                "\n"
                "\t\trc = cam_sync_util_update_parent_state(\n"
                "\t\t\tparent_row,\n"
                "\t\t\tstatus);\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_SYNC, \"Invalid parent state %d\",\n"
                "\t\t\t\tparent_row->state);\n"
                "\t\t\tspin_unlock_bh(\n"
                "\t\t\t\t&sync_dev->row_spinlocks[parent_info->sync_id]);\n"
                "\t\t\tkfree(parent_info);\n"
                "\t\t\tcontinue;\n"
                "\t\t}",
                "\tlist_for_each_entry_safe(parent_info,\n"
                "\t\ttemp_parent_info,\n"
                "\t\t&parents_list,\n"
                "\t\tlist) {\n"
                "\t\tif (parent_info->sync_id <= 0 ||\n"
                "\t\t\tparent_info->sync_id >= CAM_SYNC_MAX_OBJS) {\n"
                "\t\t\tlist_del_init(&parent_info->list);\n"
                "\t\t\tkfree(parent_info);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tparent_row = sync_dev->sync_table + parent_info->sync_id;\n"
                "\t\tspin_lock_bh(&sync_dev->row_spinlocks[parent_info->sync_id]);\n"
                "\t\tif (parent_row->state == CAM_SYNC_STATE_INVALID ||\n"
                "\t\t\tparent_row->type != CAM_SYNC_TYPE_GROUP ||\n"
                "\t\t\t!parent_row->remaining) {\n"
                "\t\t\tspin_unlock_bh(\n"
                "\t\t\t\t&sync_dev->row_spinlocks[parent_info->sync_id]);\n"
                "\t\t\tlist_del_init(&parent_info->list);\n"
                "\t\t\tkfree(parent_info);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tparent_row->remaining--;\n"
                "\n"
                "\t\trc = cam_sync_util_update_parent_state(\n"
                "\t\t\tparent_row,\n"
                "\t\t\tstatus);\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_SYNC, \"Invalid parent state %d\",\n"
                "\t\t\t\tparent_row->state);\n"
                "\t\t\tspin_unlock_bh(\n"
                "\t\t\t\t&sync_dev->row_spinlocks[parent_info->sync_id]);\n"
                "\t\t\tlist_del_init(&parent_info->list);\n"
                "\t\t\tkfree(parent_info);\n"
                "\t\t\tcontinue;\n"
                "\t\t}",
            ),
            (
                "\tif (!sync_obj || !merged_obj) {\n"
                "\t\tCAM_ERR(CAM_SYNC, \"Invalid pointer(s)\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tif (!sync_dev || !sync_obj || !merged_obj) {\n"
                "\t\tCAM_ERR(CAM_SYNC, \"Invalid pointer(s)\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
            ),
            (
                "int cam_sync_get_obj_ref(int32_t sync_obj)\n"
                "{\n"
                "\tstruct sync_table_row *row = NULL;\n"
                "\n"
                "\tif (sync_obj >= CAM_SYNC_MAX_OBJS || sync_obj <= 0)\n"
                "\t\treturn -EINVAL;",
                "int cam_sync_get_obj_ref(int32_t sync_obj)\n"
                "{\n"
                "\tstruct sync_table_row *row = NULL;\n"
                "\n"
                "\tif (!sync_dev || sync_obj >= CAM_SYNC_MAX_OBJS || sync_obj <= 0)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "int cam_sync_put_obj_ref(int32_t sync_obj)\n"
                "{\n"
                "\tstruct sync_table_row *row = NULL;\n"
                "\n"
                "\tif (sync_obj >= CAM_SYNC_MAX_OBJS || sync_obj <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trow = sync_dev->sync_table + sync_obj;\n"
                "\tatomic_dec(&row->ref_cnt);\n"
                "\tCAM_DBG(CAM_SYNC, \"put ref for obj %d\", sync_obj);\n"
                "\n"
                "\treturn 0;\n"
                "}",
                "int cam_sync_put_obj_ref(int32_t sync_obj)\n"
                "{\n"
                "\tstruct sync_table_row *row = NULL;\n"
                "\n"
                "\tif (!sync_dev || sync_obj >= CAM_SYNC_MAX_OBJS || sync_obj <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tspin_lock_bh(&sync_dev->row_spinlocks[sync_obj]);\n"
                "\trow = sync_dev->sync_table + sync_obj;\n"
                "\tif (row->state == CAM_SYNC_STATE_INVALID) {\n"
                "\t\tspin_unlock_bh(&sync_dev->row_spinlocks[sync_obj]);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tatomic_dec_if_positive(&row->ref_cnt);\n"
                "\tspin_unlock_bh(&sync_dev->row_spinlocks[sync_obj]);\n"
                "\tCAM_DBG(CAM_SYNC, \"put ref for obj %d\", sync_obj);\n"
                "\n"
                "\treturn 0;\n"
                "}",
            ),
            (
                "int cam_sync_destroy(int32_t sync_obj)\n"
                "{\n"
                "\tCAM_DBG(CAM_SYNC, \"sync_obj: %i\", sync_obj);\n"
                "\treturn cam_sync_deinit_object(sync_dev->sync_table, sync_obj);\n"
                "}",
                "int cam_sync_destroy(int32_t sync_obj)\n"
                "{\n"
                "\tif (!sync_dev)\n"
                "\t\treturn -ENODEV;\n"
                "\tCAM_DBG(CAM_SYNC, \"sync_obj: %i\", sync_obj);\n"
                "\treturn cam_sync_deinit_object(sync_dev->sync_table, sync_obj);\n"
                "}",
            ),
            (
                "int cam_sync_check_valid(int32_t sync_obj)\n"
                "{\n"
                "\tstruct sync_table_row *row = NULL;\n"
                "\n"
                "\tif (sync_obj >= CAM_SYNC_MAX_OBJS || sync_obj <= 0)\n"
                "\t\treturn -EINVAL;",
                "int cam_sync_check_valid(int32_t sync_obj)\n"
                "{\n"
                "\tstruct sync_table_row *row = NULL;\n"
                "\n"
                "\tif (!sync_dev || sync_obj >= CAM_SYNC_MAX_OBJS || sync_obj <= 0)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "int cam_sync_wait(int32_t sync_obj, uint64_t timeout_ms)\n"
                "{\n"
                "\tunsigned long timeleft;\n"
                "\tint rc = -EINVAL;\n"
                "\tstruct sync_table_row *row = NULL;\n"
                "\n"
                "\tif (sync_obj >= CAM_SYNC_MAX_OBJS || sync_obj <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trow = sync_dev->sync_table + sync_obj;\n"
                "\n"
                "\tif (row->state == CAM_SYNC_STATE_INVALID) {\n"
                "\t\tCAM_ERR(CAM_SYNC,\n"
                "\t\t\t\"Error: accessing an uninitialized sync obj = %d\",\n"
                "\t\t\tsync_obj);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\ttimeleft = wait_for_completion_timeout(&row->signaled,\n"
                "\t\tmsecs_to_jiffies(timeout_ms));\n"
                "\n"
                "\tif (!timeleft) {\n"
                "\t\tCAM_ERR(CAM_SYNC,\n"
                "\t\t\t\"Error: timed out for sync obj = %d\", sync_obj);\n"
                "\t\trc = -ETIMEDOUT;\n"
                "\t} else {\n"
                "\t\tswitch (row->state) {",
                "int cam_sync_wait(int32_t sync_obj, uint64_t timeout_ms)\n"
                "{\n"
                "\tunsigned long timeleft;\n"
                "\tint rc = -EINVAL;\n"
                "\tuint32_t state;\n"
                "\tstruct sync_table_row *row = NULL;\n"
                "\n"
                "\tif (!sync_dev || sync_obj >= CAM_SYNC_MAX_OBJS || sync_obj <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tspin_lock_bh(&sync_dev->row_spinlocks[sync_obj]);\n"
                "\trow = sync_dev->sync_table + sync_obj;\n"
                "\tif (row->state == CAM_SYNC_STATE_INVALID) {\n"
                "\t\tspin_unlock_bh(&sync_dev->row_spinlocks[sync_obj]);\n"
                "\t\tCAM_ERR(CAM_SYNC,\n"
                "\t\t\t\"Error: accessing an uninitialized sync obj = %d\",\n"
                "\t\t\tsync_obj);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tspin_unlock_bh(&sync_dev->row_spinlocks[sync_obj]);\n"
                "\n"
                "\ttimeleft = wait_for_completion_timeout(&row->signaled,\n"
                "\t\tmsecs_to_jiffies(timeout_ms));\n"
                "\n"
                "\tif (!timeleft) {\n"
                "\t\tCAM_ERR(CAM_SYNC,\n"
                "\t\t\t\"Error: timed out for sync obj = %d\", sync_obj);\n"
                "\t\trc = -ETIMEDOUT;\n"
                "\t} else {\n"
                "\t\tspin_lock_bh(&sync_dev->row_spinlocks[sync_obj]);\n"
                "\t\tstate = row->state;\n"
                "\t\tspin_unlock_bh(&sync_dev->row_spinlocks[sync_obj]);\n"
                "\t\tswitch (state) {",
            ),
            (
                "\tif (!result)\n"
                "\t\tif (copy_to_user(\n"
                "\t\t\tu64_to_user_ptr(k_ioctl->ioctl_ptr),\n"
                "\t\t\t&sync_create,\n"
                "\t\t\tk_ioctl->size))\n"
                "\t\t\treturn -EFAULT;",
                "\tif (!result) {\n"
                "\t\tif (copy_to_user(\n"
                "\t\t\tu64_to_user_ptr(k_ioctl->ioctl_ptr),\n"
                "\t\t\t&sync_create,\n"
                "\t\t\tk_ioctl->size)) {\n"
                "\t\t\tcam_sync_destroy(sync_create.sync_obj);\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\t/* need to get ref for UMD signaled fences */\n"
                "\trc = cam_sync_get_obj_ref(sync_signal.sync_obj);\n"
                "\tif (rc) {\n"
                "\t\tCAM_DBG(CAM_SYNC,\n"
                "\t\t\t\"Error: cannot signal an uninitialized sync obj = %d\",\n"
                "\t\t\tsync_signal.sync_obj);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\treturn cam_sync_signal(sync_signal.sync_obj,\n"
                "\t\tsync_signal.sync_state,\n"
                "\t\tCAM_SYNC_COMMON_SYNC_SIGNAL_EVENT);",
                "\tif (sync_signal.sync_state != CAM_SYNC_STATE_SIGNALED_SUCCESS &&\n"
                "\t\tsync_signal.sync_state != CAM_SYNC_STATE_SIGNALED_ERROR &&\n"
                "\t\tsync_signal.sync_state != CAM_SYNC_STATE_SIGNALED_CANCEL)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* need to get ref for UMD signaled fences */\n"
                "\trc = cam_sync_get_obj_ref(sync_signal.sync_obj);\n"
                "\tif (rc) {\n"
                "\t\tCAM_DBG(CAM_SYNC,\n"
                "\t\t\t\"Error: cannot signal an uninitialized sync obj = %d\",\n"
                "\t\t\tsync_signal.sync_obj);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\trc = cam_sync_signal(sync_signal.sync_obj,\n"
                "\t\tsync_signal.sync_state,\n"
                "\t\tCAM_SYNC_COMMON_SYNC_SIGNAL_EVENT);\n"
                "\tif (rc)\n"
                "\t\tcam_sync_put_obj_ref(sync_signal.sync_obj);\n"
                "\n"
                "\treturn rc;",
            ),
            (
                "\tuint32_t num_objs;\n"
                "\tuint32_t size;\n"
                "\tint result;",
                "\tuint32_t num_objs;\n"
                "\tint result;",
            ),
            (
                "\tif (sync_merge.num_objs >= CAM_SYNC_MAX_OBJS)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsize = sizeof(uint32_t) * sync_merge.num_objs;\n"
                "\tsync_objs = kzalloc(size, GFP_ATOMIC);",
                "\tif (sync_merge.num_objs <= 1 ||\n"
                "\t\tsync_merge.num_objs >= CAM_SYNC_MAX_OBJS)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsync_objs = kcalloc(sync_merge.num_objs, sizeof(uint32_t),\n"
                "\t\tGFP_KERNEL);",
            ),
            (
                "\tif (!result)\n"
                "\t\tif (copy_to_user(\n"
                "\t\t\tu64_to_user_ptr(k_ioctl->ioctl_ptr),\n"
                "\t\t\t&sync_merge,\n"
                "\t\t\tk_ioctl->size)) {\n"
                "\t\t\tkfree(sync_objs);\n"
                "\t\t\treturn -EFAULT;\n"
                "\t}",
                "\tif (!result) {\n"
                "\t\tif (copy_to_user(\n"
                "\t\t\tu64_to_user_ptr(k_ioctl->ioctl_ptr),\n"
                "\t\t\t&sync_merge,\n"
                "\t\t\tk_ioctl->size)) {\n"
                "\t\t\tcam_sync_destroy(sync_merge.merged);\n"
                "\t\t\tkfree(sync_objs);\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\tif (!eventq)\n"
                "\t\treturn -EINVAL;",
                "\tif (!eventq)\n"
                "\t\treturn 0;",
            ),
            (
                "\tmutex_lock(&sync_dev->table_lock);\n"
                "\tsync_dev->open_cnt--;",
                "\tmutex_lock(&sync_dev->table_lock);\n"
                "\tif (sync_dev->open_cnt <= 0) {\n"
                "\t\tmutex_unlock(&sync_dev->table_lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tsync_dev->open_cnt--;",
            ),
            (
                "\t\tflush_workqueue(sync_dev->work_queue);",
                "\t\tif (sync_dev->work_queue)\n"
                "\t\t\tflush_workqueue(sync_dev->work_queue);",
            ),
            (
                "\tmedia_device_cleanup(sync_dev->v4l2_dev.mdev);\n"
                "\tkfree(sync_dev->v4l2_dev.mdev);\n"
                "}",
                "\tmedia_device_cleanup(sync_dev->v4l2_dev.mdev);\n"
                "\tkfree(sync_dev->v4l2_dev.mdev);\n"
                "\tsync_dev->v4l2_dev.mdev = NULL;\n"
                "}",
            ),
            (
                "\tdbgfileptr = debugfs_create_dir(\"camera_sync\", NULL);\n"
                "\tif (!dbgfileptr) {\n"
                "\t\tCAM_ERR(CAM_SYNC,\"DebugFS could not create directory!\");\n"
                "\t\trc = -ENOENT;\n"
                "\t\tgoto end;\n"
                "\t}",
                "\tdbgfileptr = debugfs_create_dir(\"camera_sync\", NULL);\n"
                "\tif (IS_ERR_OR_NULL(dbgfileptr)) {\n"
                "\t\tif (IS_ERR(dbgfileptr) && PTR_ERR(dbgfileptr) == -ENODEV) {\n"
                "\t\t\tCAM_WARN(CAM_SYNC, \"DebugFS not enabled in kernel!\");\n"
                "\t\t} else {\n"
                "\t\t\tCAM_ERR(CAM_SYNC, \"DebugFS could not create directory!\");\n"
                "\t\t\trc = dbgfileptr ? PTR_ERR(dbgfileptr) : -ENOENT;\n"
                "\t\t}\n"
                "\t\tgoto end;\n"
                "\t}",
            ),
            (
                "\t\tCAM_ERR(CAM_SYNC,\n"
                "\t\t\t\"synx signal failed with %d, sync_obj=%d, synx_status=%d, sync_status=%d\",\n"
                "\t\t\tsync_obj, synx_status, sync_status, rc);",
                "\t\tCAM_ERR(CAM_SYNC,\n"
                "\t\t\t\"synx signal failed with %d, sync_obj=%d, synx_status=%d, sync_status=%d\",\n"
                "\t\t\trc, sync_obj, synx_status, sync_status);",
            ),
            (
                "static void cam_sync_component_unbind(struct device *dev,\n"
                "\tstruct device *master_dev, void *data)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "#if IS_REACHABLE(CONFIG_MSM_GLOBAL_SYNX)\n"
                "\tcam_sync_unregister_synx_bind_ops(&sync_dev->params);\n"
                "#endif\n"
                "\tdebugfs_remove_recursive(sync_dev->dentry);\n"
                "\tsync_dev->dentry = NULL;\n"
                "\tvideo_unregister_device(sync_dev->vdev);\n"
                "\tv4l2_device_unregister(sync_dev->vdev->v4l2_dev);\n"
                "\tcam_sync_media_controller_cleanup(sync_dev);\n"
                "\tvideo_device_release(sync_dev->vdev);\n"
                "\tif (sync_dev->work_queue) {\n"
                "\t\tdestroy_workqueue(sync_dev->work_queue);\n"
                "\t\tsync_dev->work_queue = NULL;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < CAM_SYNC_MAX_OBJS; i++)\n"
                "\t\tspin_lock_init(&sync_dev->row_spinlocks[i]);\n"
                "\n"
                "\tkfree(sync_dev);\n"
                "\tsync_dev = NULL;\n"
                "}",
                "static void cam_sync_component_unbind(struct device *dev,\n"
                "\tstruct device *master_dev, void *data)\n"
                "{\n"
                "\tint i;\n"
                "\tstruct workqueue_struct *wq;\n"
                "\n"
                "\tif (!sync_dev)\n"
                "\t\treturn;\n"
                "\n"
                "#if IS_REACHABLE(CONFIG_MSM_GLOBAL_SYNX)\n"
                "\tcam_sync_unregister_synx_bind_ops(&sync_dev->params);\n"
                "#endif\n"
                "\tdebugfs_remove_recursive(sync_dev->dentry);\n"
                "\tsync_dev->dentry = NULL;\n"
                "\tvideo_unregister_device(sync_dev->vdev);\n"
                "\tv4l2_device_unregister(sync_dev->vdev->v4l2_dev);\n"
                "\tcam_sync_media_controller_cleanup(sync_dev);\n"
                "\tvideo_device_release(sync_dev->vdev);\n"
                "\twq = xchg(&sync_dev->work_queue, NULL);\n"
                "\tif (wq)\n"
                "\t\tdestroy_workqueue(wq);\n"
                "\n"
                "\tfor (i = 0; i < CAM_SYNC_MAX_OBJS; i++)\n"
                "\t\tspin_lock_init(&sync_dev->row_spinlocks[i]);\n"
                "\n"
                "\tmutex_destroy(&sync_dev->table_lock);\n"
                "\tkfree(sync_dev);\n"
                "\tsync_dev = NULL;\n"
                "}",
            ),
        ],
    )

    # =========================================================================
    # 13. techpack/camera/drivers/cam_sync/cam_sync_util.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sync/cam_sync_util.c",
        "/* COS17_R10_W1A_CAM_SYNC_UTIL_FIX */",
        "cam_sync_util.c pointer arithmetic bounds, group init checks, leak fixes, work_queue and event len guards",
        [
            (
                "\tint rc = 0;\n"
                "\n"
                "\tmutex_lock(&sync_dev->table_lock);",
                "\tint rc = 0;\n"
                "\n"
                "\tif (!sync_dev || !idx) /* COS17_R10_W1A_CAM_SYNC_UTIL_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&sync_dev->table_lock);",
            ),
            (
                "\tstruct sync_table_row *row = table + idx;\n"
                "\n"
                "\tif (!table || idx <= 0 || idx >= CAM_SYNC_MAX_OBJS)\n"
                "\t\treturn -EINVAL;",
                "\tstruct sync_table_row *row;\n"
                "\n"
                "\tif (!table || idx <= 0 || idx >= CAM_SYNC_MAX_OBJS)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trow = table + idx;",
            ),
            (
                "\tstruct sync_table_row *row = table + idx;\n"
                "\tstruct sync_table_row *child_row = NULL;\n"
                "\n"
                "\tcam_sync_init_row(table, idx, \"merged_fence\", CAM_SYNC_TYPE_GROUP);",
                "\tstruct sync_table_row *row;\n"
                "\tstruct sync_table_row *child_row = NULL;\n"
                "\n"
                "\tif (!table || idx <= 0 || idx >= CAM_SYNC_MAX_OBJS ||\n"
                "\t\t!sync_objs || num_objs <= 1)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trow = table + idx;\n"
                "\trc = cam_sync_init_row(table, idx, \"merged_fence\",\n"
                "\t\tCAM_SYNC_TYPE_GROUP);\n"
                "\tif (rc)\n"
                "\t\treturn rc;",
            ),
            (
                "\tfor (i = 0; i < num_objs; i++) {\n"
                "\t\tchild_row = table + sync_objs[i];",
                "\tfor (i = 0; i < num_objs; i++) {\n"
                "\t\tif (sync_objs[i] <= 0 || sync_objs[i] >= CAM_SYNC_MAX_OBJS ||\n"
                "\t\t\tsync_objs[i] == idx) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto clean_children_info;\n"
                "\t\t}\n"
                "\t\tchild_row = table + sync_objs[i];",
            ),
            (
                "clean_children_info:\n"
                "\trow->state = CAM_SYNC_STATE_INVALID;",
                "clean_children_info:\n"
                "\trow->remaining = 0;\n"
                "\trow->state = CAM_SYNC_STATE_INVALID;",
            ),
            (
                "\tstruct sync_table_row      *row = table + idx;\n"
                "\tstruct sync_child_info     *child_info, *temp_child;\n"
                "\tstruct sync_callback_info  *sync_cb, *temp_cb;\n"
                "\tstruct sync_parent_info    *parent_info, *temp_parent;\n"
                "\tstruct sync_user_payload   *upayload_info, *temp_upayload;\n"
                "\tstruct sync_table_row      *child_row = NULL, *parent_row = NULL;\n"
                "\tstruct list_head            temp_child_list, temp_parent_list;\n"
                "\n"
                "\tif (!table || idx <= 0 || idx >= CAM_SYNC_MAX_OBJS)\n"
                "\t\treturn -EINVAL;",
                "\tstruct sync_table_row      *row;\n"
                "\tstruct sync_child_info     *child_info, *temp_child;\n"
                "\tstruct sync_callback_info  *sync_cb, *temp_cb;\n"
                "\tstruct sync_parent_info    *parent_info, *temp_parent;\n"
                "\tstruct sync_user_payload   *upayload_info, *temp_upayload;\n"
                "\tstruct sync_table_row      *child_row = NULL, *parent_row = NULL;\n"
                "\tstruct list_head            temp_child_list, temp_parent_list;\n"
                "\n"
                "\tif (!table || idx <= 0 || idx >= CAM_SYNC_MAX_OBJS)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trow = table + idx;",
            ),
            (
                "\tlist_for_each_entry_safe(child_info, temp_child, &row->children_list,\n"
                "\t\tlist) {\n"
                "\t\tif (child_info->sync_id <= 0)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tlist_del_init(&child_info->list);\n"
                "\t\tlist_add_tail(&child_info->list, &temp_child_list);\n"
                "\t}\n"
                "\n"
                "\tlist_for_each_entry_safe(parent_info, temp_parent, &row->parents_list,\n"
                "\t\tlist) {\n"
                "\t\tif (parent_info->sync_id <= 0)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tlist_del_init(&parent_info->list);\n"
                "\t\tlist_add_tail(&parent_info->list, &temp_parent_list);\n"
                "\t}",
                "\tlist_for_each_entry_safe(child_info, temp_child, &row->children_list,\n"
                "\t\tlist) {\n"
                "\t\tif (child_info->sync_id <= 0 ||\n"
                "\t\t\tchild_info->sync_id >= CAM_SYNC_MAX_OBJS) {\n"
                "\t\t\tlist_del_init(&child_info->list);\n"
                "\t\t\tkfree(child_info);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\tlist_del_init(&child_info->list);\n"
                "\t\tlist_add_tail(&child_info->list, &temp_child_list);\n"
                "\t}\n"
                "\n"
                "\tlist_for_each_entry_safe(parent_info, temp_parent, &row->parents_list,\n"
                "\t\tlist) {\n"
                "\t\tif (parent_info->sync_id <= 0 ||\n"
                "\t\t\tparent_info->sync_id >= CAM_SYNC_MAX_OBJS) {\n"
                "\t\t\tlist_del_init(&parent_info->list);\n"
                "\t\t\tkfree(parent_info);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\tlist_del_init(&parent_info->list);\n"
                "\t\tlist_add_tail(&parent_info->list, &temp_parent_list);\n"
                "\t}",
            ),
            (
                "void cam_sync_util_cb_dispatch(struct work_struct *cb_dispatch_work)\n"
                "{\n"
                "\tstruct sync_callback_info *cb_info = container_of(cb_dispatch_work,\n"
                "\t\tstruct sync_callback_info,\n"
                "\t\tcb_dispatch_work);\n"
                "\tsync_callback sync_data = cb_info->callback_func;\n"
                "\n"
                "\tcam_common_util_thread_switch_delay_detect(\n"
                "\t\t\"CAM-SYNC workq schedule\",\n"
                "\t\tcb_info->workq_scheduled_ts,\n"
                "\t\tCAM_WORKQ_SCHEDULE_TIME_THRESHOLD);\n"
                "\tsync_data(cb_info->sync_obj, cb_info->status, cb_info->cb_data);",
                "void cam_sync_util_cb_dispatch(struct work_struct *cb_dispatch_work)\n"
                "{\n"
                "\tstruct sync_callback_info *cb_info;\n"
                "\tsync_callback sync_data;\n"
                "\n"
                "\tif (!cb_dispatch_work)\n"
                "\t\treturn;\n"
                "\n"
                "\tcb_info = container_of(cb_dispatch_work,\n"
                "\t\tstruct sync_callback_info,\n"
                "\t\tcb_dispatch_work);\n"
                "\tsync_data = cb_info->callback_func;\n"
                "\n"
                "\tcam_common_util_thread_switch_delay_detect(\n"
                "\t\t\"CAM-SYNC workq schedule\",\n"
                "\t\tcb_info->workq_scheduled_ts,\n"
                "\t\tCAM_WORKQ_SCHEDULE_TIME_THRESHOLD);\n"
                "\tif (sync_data)\n"
                "\t\tsync_data(cb_info->sync_obj, cb_info->status,\n"
                "\t\t\tcb_info->cb_data);",
            ),
            (
                "\t\tqueue_work(sync_dev->work_queue,\n"
                "\t\t\t&sync_cb->cb_dispatch_work);",
                "\t\tif (sync_dev->work_queue)\n"
                "\t\t\tqueue_work(sync_dev->work_queue,\n"
                "\t\t\t\t&sync_cb->cb_dispatch_work);\n"
                "\t\telse\n"
                "\t\t\tkfree(sync_cb);",
            ),
            (
                "\tmemset(&event, 0, sizeof(event));\n"
                "\tif (sync_dev->version == CAM_SYNC_V4L_EVENT_V2) {",
                "\tif (!payload || len < 0 ||\n"
                "\t\tlen > CAM_SYNC_PAYLOAD_WORDS * sizeof(__u64) ||\n"
                "\t\t!sync_dev->vdev)\n"
                "\t\treturn;\n"
                "\n"
                "\tmemset(&event, 0, sizeof(event));\n"
                "\tif (sync_dev->version == CAM_SYNC_V4L_EVENT_V2) {",
            ),
        ],
    )

    # =========================================================================
    # 14. techpack/camera/drivers/cam_smmu/cam_smmu_api.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_smmu/cam_smmu_api.c",
        "/* COS17_R10_W1A_CAM_SMMU_API_FIX */",
        "cam_smmu_api.c PF lock/snapshot, handle race, scratch bounds, sgl NULL, of_node_put, wrong devm_kfree fix",
        [
            (
                "\tstruct cam_smmu_pf_info  pf_info;\n"
                "\n"
                "\tmutex_lock(&iommu_cb_set.payload_list_lock);",
                "\tstruct cam_smmu_pf_info  pf_info; /* COS17_R10_W1A_CAM_SMMU_API_FIX */\n"
                "\tvoid (*handlers[CAM_SMMU_CB_MAX])(struct cam_smmu_pf_info *);\n"
                "\tvoid *tokens[CAM_SMMU_CB_MAX];\n"
                "\n"
                "\tmutex_lock(&iommu_cb_set.payload_list_lock);",
            ),
            (
                "\t/* Dereference the payload to call the handler */\n"
                "\tidx = payload->idx;\n"
                "\tbuf_info = cam_smmu_find_closest_mapping(idx, (void *)payload->iova);\n"
                "\tif (buf_info != 0)\n"
                "\t\tCAM_INFO(CAM_SMMU, \"closest buf 0x%x idx %d\", buf_info, idx);\n"
                "\n"
                "\tpf_info.domain = payload->domain;\n"
                "\tpf_info.dev    = payload->dev;\n"
                "\tpf_info.iova  = payload->iova;\n"
                "\tpf_info.flags = payload->flags;\n"
                "\tpf_info.buf_info = buf_info;\n"
                "\tpf_info.bid = fault_ids.bid;\n"
                "\tpf_info.pid = fault_ids.pid;\n"
                "\tpf_info.mid = fault_ids.mid;\n"
                "\n"
                "\tfor (j = 0; j < CAM_SMMU_CB_MAX; j++) {\n"
                "\t\tif ((iommu_cb_set.cb_info[idx].handler[j])) {\n"
                "\t\t\tpf_info.token = iommu_cb_set.cb_info[idx].token[j];\n"
                "\t\t\tiommu_cb_set.cb_info[idx].handler[j](&pf_info);\n"
                "\t\t}\n"
                "\t}\n"
                "\tcam_smmu_dump_cb_info(idx);\n"
                "\tkfree(payload);",
                "\t/* Dereference the payload to call the handler */\n"
                "\tidx = payload->idx;\n"
                "\tif (idx < 0 || idx >= iommu_cb_set.cb_num) {\n"
                "\t\tkfree(payload);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&iommu_cb_set.cb_info[idx].lock);\n"
                "\tbuf_info = cam_smmu_find_closest_mapping(idx, (void *)payload->iova);\n"
                "\tfor (j = 0; j < CAM_SMMU_CB_MAX; j++) {\n"
                "\t\thandlers[j] = iommu_cb_set.cb_info[idx].handler[j];\n"
                "\t\ttokens[j] = iommu_cb_set.cb_info[idx].token[j];\n"
                "\t}\n"
                "\tmutex_unlock(&iommu_cb_set.cb_info[idx].lock);\n"
                "\tif (buf_info != 0)\n"
                "\t\tCAM_INFO(CAM_SMMU, \"closest buf 0x%x idx %d\", buf_info, idx);\n"
                "\n"
                "\tpf_info.domain = payload->domain;\n"
                "\tpf_info.dev    = payload->dev;\n"
                "\tpf_info.iova  = payload->iova;\n"
                "\tpf_info.flags = payload->flags;\n"
                "\tpf_info.buf_info = buf_info;\n"
                "\tpf_info.bid = fault_ids.bid;\n"
                "\tpf_info.pid = fault_ids.pid;\n"
                "\tpf_info.mid = fault_ids.mid;\n"
                "\n"
                "\tfor (j = 0; j < CAM_SMMU_CB_MAX; j++) {\n"
                "\t\tif (handlers[j]) {\n"
                "\t\t\tpf_info.token = tokens[j];\n"
                "\t\t\thandlers[j](&pf_info);\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_lock(&iommu_cb_set.cb_info[idx].lock);\n"
                "\tcam_smmu_dump_cb_info(idx);\n"
                "\tmutex_unlock(&iommu_cb_set.cb_info[idx].lock);\n"
                "\tkfree(payload);",
            ),
            (
                "\t\tiommu_cb_set.cb_info[idx].cb_count++;\n"
                "\n"
                "\t\tfor (i = 0; i < iommu_cb_set.cb_info[idx].cb_count; i++) {\n"
                "\t\t\tif (iommu_cb_set.cb_info[idx].token[i] == NULL) {\n"
                "\t\t\t\tiommu_cb_set.cb_info[idx].token[i] = token;\n"
                "\t\t\t\tiommu_cb_set.cb_info[idx].handler[i] =\n"
                "\t\t\t\t\thandler_cb;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}",
                "\t\tfor (i = 0; i < CAM_SMMU_CB_MAX; i++) {\n"
                "\t\t\tif (iommu_cb_set.cb_info[idx].token[i] == NULL) {\n"
                "\t\t\t\tiommu_cb_set.cb_info[idx].token[i] = token;\n"
                "\t\t\t\tiommu_cb_set.cb_info[idx].handler[i] =\n"
                "\t\t\t\t\thandler_cb;\n"
                "\t\t\t\tiommu_cb_set.cb_info[idx].cb_count++;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}",
            ),
            (
                "\t\tif (!strcmp(iommu_cb_set.cb_info[idx].name[0], cb_name))\n"
                "\t\t\tbreak;",
                "\t\tif (iommu_cb_set.cb_info[idx].name[0] &&\n"
                "\t\t\t!strcmp(iommu_cb_set.cb_info[idx].name[0], cb_name))\n"
                "\t\t\tbreak;",
            ),
            (
                "\t\t\tif (strcmp(iommu_cb_set.cb_info[i].name[j], name))\n"
                "\t\t\t\tcontinue;\n"
                "\n"
                "\t\t\tif (iommu_cb_set.cb_info[i].handle == HANDLE_INIT) {\n"
                "\t\t\t\tmutex_lock(&iommu_cb_set.cb_info[i].lock);\n"
                "\t\t\t\t/* make sure handle is unique and non-zero*/\n"
                "\t\t\t\tdo {\n"
                "\t\t\t\t\thandle =\n"
                "\t\t\t\t\t\tcam_smmu_create_iommu_handle(i);\n"
                "\t\t\t\t} while (cam_smmu_is_hdl_nonunique_or_null(\n"
                "\t\t\t\t\t\thandle));\n"
                "\n"
                "\t\t\t\t/* put handle in the table */\n"
                "\t\t\t\tiommu_cb_set.cb_info[i].handle = handle;\n"
                "\t\t\t\tiommu_cb_set.cb_info[i].cb_count = 0;\n"
                "\t\t\t\tif (iommu_cb_set.cb_info[i].is_secure)\n"
                "\t\t\t\t\tiommu_cb_set.cb_info[i].secure_count++;\n"
                "\n"
                "\t\t\t\tif (iommu_cb_set.cb_info[i].is_mul_client)\n"
                "\t\t\t\t\tiommu_cb_set.cb_info[i].device_count++;\n"
                "\n"
                "\t\t\t\t*hdl = handle;\n"
                "\t\t\t\tCAM_DBG(CAM_SMMU, \"%s creates handle 0x%x\",\n"
                "\t\t\t\t\tname, handle);\n"
                "\t\t\t\tmutex_unlock(&iommu_cb_set.cb_info[i].lock);\n"
                "\t\t\t\trc = 0;\n"
                "\t\t\t\tgoto end;\n"
                "\t\t\t} else {\n"
                "\t\t\t\tmutex_lock(&iommu_cb_set.cb_info[i].lock);\n"
                "\t\t\t\tif (iommu_cb_set.cb_info[i].is_secure) {",
                "\t\t\tif (!iommu_cb_set.cb_info[i].name[j] ||\n"
                "\t\t\t\tstrcmp(iommu_cb_set.cb_info[i].name[j], name))\n"
                "\t\t\t\tcontinue;\n"
                "\n"
                "\t\t\tmutex_lock(&iommu_cb_set.cb_info[i].lock);\n"
                "\t\t\tif (iommu_cb_set.cb_info[i].handle == HANDLE_INIT) {\n"
                "\t\t\t\t/* make sure handle is unique and non-zero*/\n"
                "\t\t\t\tdo {\n"
                "\t\t\t\t\thandle =\n"
                "\t\t\t\t\t\tcam_smmu_create_iommu_handle(i);\n"
                "\t\t\t\t} while (cam_smmu_is_hdl_nonunique_or_null(\n"
                "\t\t\t\t\t\thandle));\n"
                "\n"
                "\t\t\t\t/* put handle in the table */\n"
                "\t\t\t\tiommu_cb_set.cb_info[i].handle = handle;\n"
                "\t\t\t\tiommu_cb_set.cb_info[i].cb_count = 0;\n"
                "\t\t\t\tif (iommu_cb_set.cb_info[i].is_secure)\n"
                "\t\t\t\t\tiommu_cb_set.cb_info[i].secure_count++;\n"
                "\n"
                "\t\t\t\tif (iommu_cb_set.cb_info[i].is_mul_client)\n"
                "\t\t\t\t\tiommu_cb_set.cb_info[i].device_count++;\n"
                "\n"
                "\t\t\t\t*hdl = handle;\n"
                "\t\t\t\tCAM_DBG(CAM_SMMU, \"%s creates handle 0x%x\",\n"
                "\t\t\t\t\tname, handle);\n"
                "\t\t\t\tmutex_unlock(&iommu_cb_set.cb_info[i].lock);\n"
                "\t\t\t\trc = 0;\n"
                "\t\t\t\tgoto end;\n"
                "\t\t\t} else {\n"
                "\t\t\t\tif (iommu_cb_set.cb_info[i].is_secure) {",
            ),
            (
                "\tif (start > mapping->bits)\n"
                "\t\treturn -ENOMEM;",
                "\tif (start >= mapping->bits || count > mapping->bits ||\n"
                "\t\tstart > mapping->bits - count)\n"
                "\t\treturn -ENOMEM;",
            ),
            (
                "\tunsigned int start = (addr - mapping->base) >>\n"
                "\t\t\t     (mapping->order + PAGE_SHIFT);\n"
                "\tunsigned int count = ((size >> PAGE_SHIFT) +\n"
                "\t\t\t      (1 << mapping->order) - 1) >> mapping->order;\n"
                "\n"
                "\tif (!addr) {\n"
                "\t\tCAM_ERR(CAM_SMMU, \"Error: Invalid address\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (start + count > mapping->bits) {\n"
                "\t\tCAM_ERR(CAM_SMMU, \"Error: Invalid page bits in scratch map\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * Transparently, add a guard page to the total count of pages\n"
                "\t * to be freed\n"
                "\t */\n"
                "\tcount++;\n"
                "\tbitmap_clear(mapping->bitmap, start, count);",
                "\tunsigned int start, count;\n"
                "\n"
                "\tif (!mapping || !mapping->bitmap || !addr ||\n"
                "\t\taddr < mapping->base) {\n"
                "\t\tCAM_ERR(CAM_SMMU, \"Error: Invalid address\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tstart = (addr - mapping->base) >> (mapping->order + PAGE_SHIFT);\n"
                "\tcount = ((PAGE_ALIGN(size) >> PAGE_SHIFT) +\n"
                "\t\t (1 << mapping->order) - 1) >> mapping->order;\n"
                "\t/*\n"
                "\t * Transparently, add a guard page to the total count of pages\n"
                "\t * to be freed\n"
                "\t */\n"
                "\tcount++;\n"
                "\tif (count > mapping->bits || start > mapping->bits - count) {\n"
                "\t\tCAM_ERR(CAM_SMMU, \"Error: Invalid page bits in scratch map\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tbitmap_clear(mapping->bitmap, start, count);",
            ),
            (
                "\tmutex_lock(&iommu_cb_set.cb_info[idx].lock);\n"
                "\tif (iommu_cb_set.cb_info[idx].is_fw_allocated) {",
                "\tmutex_lock(&iommu_cb_set.cb_info[idx].lock);\n"
                "\tif (iommu_cb_set.cb_info[idx].handle != smmu_hdl) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto unlock_and_end;\n"
                "\t}\n"
                "\tif (iommu_cb_set.cb_info[idx].is_fw_allocated) {",
            ),
            (
                "\tmutex_lock(&iommu_cb_set.cb_info[idx].lock);\n"
                "\tif (!iommu_cb_set.cb_info[idx].is_fw_allocated) {",
                "\tmutex_lock(&iommu_cb_set.cb_info[idx].lock);\n"
                "\tif (iommu_cb_set.cb_info[idx].handle != smmu_hdl) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto unlock_and_end;\n"
                "\t}\n"
                "\tif (!iommu_cb_set.cb_info[idx].is_fw_allocated) {",
            ),
            (
                "\tmutex_lock(&iommu_cb_set.cb_info[idx].lock);\n"
                "\tif (iommu_cb_set.cb_info[idx].is_qdss_allocated) {",
                "\tmutex_lock(&iommu_cb_set.cb_info[idx].lock);\n"
                "\tif (iommu_cb_set.cb_info[idx].handle != smmu_hdl) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto unlock_and_end;\n"
                "\t}\n"
                "\tif (iommu_cb_set.cb_info[idx].is_qdss_allocated) {",
            ),
            (
                "\tmutex_lock(&iommu_cb_set.cb_info[idx].lock);\n"
                "\tif (!iommu_cb_set.cb_info[idx].is_qdss_allocated) {",
                "\tmutex_lock(&iommu_cb_set.cb_info[idx].lock);\n"
                "\tif (iommu_cb_set.cb_info[idx].handle != smmu_hdl) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto unlock_and_end;\n"
                "\t}\n"
                "\tif (!iommu_cb_set.cb_info[idx].is_qdss_allocated) {",
            ),
            (
                "\tmutex_lock(&iommu_cb_set.cb_info[idx].lock);\n"
                "\t*iova = iommu_cb_set.cb_info[idx].io_info.iova_start;",
                "\tmutex_lock(&iommu_cb_set.cb_info[idx].lock);\n"
                "\tif (iommu_cb_set.cb_info[idx].handle != smmu_hdl) {\n"
                "\t\tmutex_unlock(&iommu_cb_set.cb_info[idx].lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\t*iova = iommu_cb_set.cb_info[idx].io_info.iova_start;",
            ),
            (
                "\tmutex_lock(&iommu_cb_set.cb_info[idx].lock);\n"
                "\tcb = &iommu_cb_set.cb_info[idx];",
                "\tmutex_lock(&iommu_cb_set.cb_info[idx].lock);\n"
                "\tcb = &iommu_cb_set.cb_info[idx];\n"
                "\tif (cb->handle != smmu_hdl) {\n"
                "\t\tmutex_unlock(&iommu_cb_set.cb_info[idx].lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
            ),
            (
                "\t\tCAM_ERR(CAM_SMMU, \"Invalid region id: %d for smmu hdl: %X\",\n"
                "\t\t\tsmmu_hdl, region_id);",
                "\t\tCAM_ERR(CAM_SMMU, \"Invalid region id: %d for smmu hdl: %X\",\n"
                "\t\t\tregion_id, smmu_hdl);",
            ),
            (
                "\tidx = GET_SMMU_TABLE_IDX(smmu_hdl);\n"
                "\tif (idx < 0 || idx >= iommu_cb_set.cb_num) {\n"
                "\t\tCAM_ERR(CAM_SMMU,\n"
                "\t\t\t\"Error: handle or index invalid. idx = %d hdl = %x\",\n"
                "\t\t\tidx, smmu_hdl);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!iommu_cb_set.cb_info[idx].secheap_support) {\n"
                "\t\tCAM_ERR(CAM_SMMU, \"Secondary heap not supported\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&iommu_cb_set.cb_info[idx].lock);\n"
                "\n"
                "\tif (iommu_cb_set.cb_info[idx].is_secheap_allocated) {",
                "\tif (smmu_hdl == HANDLE_INIT)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tidx = GET_SMMU_TABLE_IDX(smmu_hdl);\n"
                "\tif (idx < 0 || idx >= iommu_cb_set.cb_num) {\n"
                "\t\tCAM_ERR(CAM_SMMU,\n"
                "\t\t\t\"Error: handle or index invalid. idx = %d hdl = %x\",\n"
                "\t\t\tidx, smmu_hdl);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!iommu_cb_set.cb_info[idx].secheap_support) {\n"
                "\t\tCAM_ERR(CAM_SMMU, \"Secondary heap not supported\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&iommu_cb_set.cb_info[idx].lock);\n"
                "\tif (iommu_cb_set.cb_info[idx].handle != smmu_hdl) {\n"
                "\t\tmutex_unlock(&iommu_cb_set.cb_info[idx].lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (iommu_cb_set.cb_info[idx].is_secheap_allocated) {",
            ),
            (
                "err_unmap_sg:\n"
                "\tdma_buf_unmap_attachment(secheap_buf->attach,\n"
                "\t\tsecheap_buf->table,\n"
                "\t\tDMA_BIDIRECTIONAL);\n"
                "err_detach:\n"
                "\tdma_buf_detach(secheap_buf->buf,\n"
                "\t\tsecheap_buf->attach);\n"
                "err_put:\n"
                "\tdma_buf_put(secheap_buf->buf);",
                "err_unmap_sg:\n"
                "\tdma_buf_unmap_attachment(secheap_buf->attach,\n"
                "\t\tsecheap_buf->table,\n"
                "\t\tDMA_BIDIRECTIONAL);\n"
                "err_detach:\n"
                "\tsecheap_buf->table = NULL;\n"
                "\tdma_buf_detach(secheap_buf->buf,\n"
                "\t\tsecheap_buf->attach);\n"
                "err_put:\n"
                "\tsecheap_buf->attach = NULL;\n"
                "\tdma_buf_put(secheap_buf->buf);\n"
                "\tsecheap_buf->buf = NULL;",
            ),
            (
                "\tidx = GET_SMMU_TABLE_IDX(smmu_hdl);\n"
                "\tif (idx < 0 || idx >= iommu_cb_set.cb_num) {\n"
                "\t\tCAM_ERR(CAM_SMMU,\n"
                "\t\t\t\"Error: handle or index invalid. idx = %d hdl = %x\",\n"
                "\t\t\tidx, smmu_hdl);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!iommu_cb_set.cb_info[idx].secheap_support) {\n"
                "\t\tCAM_ERR(CAM_SMMU, \"Secondary heap not supported\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tmutex_lock(&iommu_cb_set.cb_info[idx].lock);\n"
                "\n"
                "\tif (!iommu_cb_set.cb_info[idx].is_secheap_allocated) {",
                "\tif (smmu_hdl == HANDLE_INIT)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tidx = GET_SMMU_TABLE_IDX(smmu_hdl);\n"
                "\tif (idx < 0 || idx >= iommu_cb_set.cb_num) {\n"
                "\t\tCAM_ERR(CAM_SMMU,\n"
                "\t\t\t\"Error: handle or index invalid. idx = %d hdl = %x\",\n"
                "\t\t\tidx, smmu_hdl);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!iommu_cb_set.cb_info[idx].secheap_support) {\n"
                "\t\tCAM_ERR(CAM_SMMU, \"Secondary heap not supported\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tmutex_lock(&iommu_cb_set.cb_info[idx].lock);\n"
                "\tif (iommu_cb_set.cb_info[idx].handle != smmu_hdl) {\n"
                "\t\tmutex_unlock(&iommu_cb_set.cb_info[idx].lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!iommu_cb_set.cb_info[idx].is_secheap_allocated) {",
            ),
            (
                "\tdma_buf_detach(secheap_buf->buf, secheap_buf->attach);\n"
                "\tdma_buf_put(secheap_buf->buf);\n"
                "\tiommu_cb_set.cb_info[idx].is_secheap_allocated = false;",
                "\tdma_buf_detach(secheap_buf->buf, secheap_buf->attach);\n"
                "\tdma_buf_put(secheap_buf->buf);\n"
                "\tsecheap_buf->table = NULL;\n"
                "\tsecheap_buf->attach = NULL;\n"
                "\tsecheap_buf->buf = NULL;\n"
                "\tiommu_cb_set.cb_info[idx].is_secheap_allocated = false;",
            ),
            (
                "\t\tif (IS_ERR_OR_NULL(table)) {\n"
                "\t\t\trc = table ? PTR_ERR(table) : -ENOMEM;\n"
                "\t\t\tCAM_ERR(CAM_SMMU, \"Error: dma map attachment failed\");\n"
                "\t\t\tgoto err_detach;\n"
                "\t\t}\n"
                "\n"
                "\t\tdomain = iommu_cb_set.cb_info[idx].domain;",
                "\t\tif (IS_ERR_OR_NULL(table)) {\n"
                "\t\t\trc = table ? PTR_ERR(table) : -ENOMEM;\n"
                "\t\t\tCAM_ERR(CAM_SMMU, \"Error: dma map attachment failed\");\n"
                "\t\t\tgoto err_detach;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (!table->sgl) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tCAM_ERR(CAM_SMMU, \"Error: table sgl is null\");\n"
                "\t\t\tgoto err_unmap_sg;\n"
                "\t\t}\n"
                "\n"
                "\t\tdomain = iommu_cb_set.cb_info[idx].domain;",
            ),
            (
                "\t\t*paddr_ptr = sg_dma_address(table->sgl);\n"
                "\t\t*len_ptr = (size_t)buf->size;",
                "\t\tif (!table->sgl) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tCAM_ERR(CAM_SMMU, \"Error: table sgl is null\");\n"
                "\t\t\tgoto err_unmap_sg;\n"
                "\t\t}\n"
                "\n"
                "\t\t*paddr_ptr = sg_dma_address(table->sgl);\n"
                "\t\t*len_ptr = (size_t)buf->size;",
            ),
            (
                "err_alloc:\n"
                "\tif (region_id == CAM_SMMU_REGION_SHARED) {\n"
                "\t\tcam_smmu_free_iova(iova,\n"
                "\t\t\tsize,\n"
                "\t\t\tiommu_cb_set.cb_info[idx].handle);\n"
                "\n"
                "\t\tiommu_unmap(iommu_cb_set.cb_info[idx].domain,\n"
                "\t\t\t*paddr_ptr,\n"
                "\t\t\t*len_ptr);\n"
                "\t}",
                "err_alloc:\n"
                "\tif (region_id == CAM_SMMU_REGION_SHARED) {\n"
                "\t\tiommu_cb_set.cb_info[idx].shared_mapping_size -= *len_ptr;\n"
                "\t\tcam_smmu_free_iova(iova,\n"
                "\t\t\tsize,\n"
                "\t\t\tiommu_cb_set.cb_info[idx].handle);\n"
                "\n"
                "\t\tiommu_unmap(iommu_cb_set.cb_info[idx].domain,\n"
                "\t\t\t*paddr_ptr,\n"
                "\t\t\t*len_ptr);\n"
                "\t} else if (region_id == CAM_SMMU_REGION_IO) {\n"
                "\t\tiommu_cb_set.cb_info[idx].io_mapping_size -= *len_ptr;\n"
                "\t}",
            ),
            (
                "\tattach = dma_buf_attach(dmabuf, iommu_cb_set.cb_info[idx].dev);\n"
                "\tif (IS_ERR_OR_NULL(attach)) {\n"
                "\t\tCAM_ERR(CAM_SMMU,\n"
                "\t\t\t\"Error: dma buf attach failed, idx=%d, ion_fd=%d\",\n"
                "\t\t\tidx, ion_fd);\n"
                "\t\trc = PTR_ERR(attach);\n"
                "\t\tgoto err_out;\n"
                "\t}\n"
                "\n"
                "\tattach->dma_map_attrs |= DMA_ATTR_SKIP_CPU_SYNC;\n"
                "\n"
                "\ttable = dma_buf_map_attachment(attach, dma_dir);\n"
                "\tif (IS_ERR_OR_NULL(table)) {\n"
                "\t\tCAM_ERR(CAM_SMMU, \"Error: dma buf map attachment failed\");\n"
                "\t\trc = PTR_ERR(table);\n"
                "\t\tgoto err_detach;\n"
                "\t}\n"
                "\n"
                "\t/* return addr and len to client */\n"
                "\t*paddr_ptr = sg_phys(table->sgl);",
                "\tattach = dma_buf_attach(dmabuf, iommu_cb_set.cb_info[idx].dev);\n"
                "\tif (IS_ERR_OR_NULL(attach)) {\n"
                "\t\tCAM_ERR(CAM_SMMU,\n"
                "\t\t\t\"Error: dma buf attach failed, idx=%d, ion_fd=%d\",\n"
                "\t\t\tidx, ion_fd);\n"
                "\t\trc = attach ? PTR_ERR(attach) : -ENOMEM;\n"
                "\t\tgoto err_out;\n"
                "\t}\n"
                "\n"
                "\tattach->dma_map_attrs |= DMA_ATTR_SKIP_CPU_SYNC;\n"
                "\n"
                "\ttable = dma_buf_map_attachment(attach, dma_dir);\n"
                "\tif (IS_ERR_OR_NULL(table)) {\n"
                "\t\tCAM_ERR(CAM_SMMU, \"Error: dma buf map attachment failed\");\n"
                "\t\trc = table ? PTR_ERR(table) : -ENOMEM;\n"
                "\t\tgoto err_detach;\n"
                "\t}\n"
                "\n"
                "\tif (!table->sgl) {\n"
                "\t\tCAM_ERR(CAM_SMMU, \"Error: table sgl is null\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto err_unmap_sg;\n"
                "\t}\n"
                "\n"
                "\t/* return addr and len to client */\n"
                "\t*paddr_ptr = sg_phys(table->sgl);",
            ),
            (
                "\t\tif (rc < 0) {\n"
                "\t\t\tof_node_put(mem_map_node);\n"
                "\t\t\tCAM_ERR(CAM_SMMU, \"IOVA region not found\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\trc = of_property_read_u32(child_node,\n"
                "\t\t\t\"iova-region-start\", &region_start);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tof_node_put(mem_map_node);\n"
                "\t\t\tCAM_ERR(CAM_SMMU, \"Failed to read iova-region-start\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\trc = of_property_read_u32(child_node,\n"
                "\t\t\t\"iova-region-len\", &region_len);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tof_node_put(mem_map_node);\n"
                "\t\t\tCAM_ERR(CAM_SMMU, \"Failed to read iova-region-len\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\trc = of_property_read_u32(child_node,\n"
                "\t\t\t\"iova-region-id\", &region_id);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tof_node_put(mem_map_node);\n"
                "\t\t\tCAM_ERR(CAM_SMMU, \"Failed to read iova-region-id\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (strcmp(region_name, qdss_region_name) == 0) {\n"
                "\t\t\trc = of_property_read_u32(child_node,\n"
                "\t\t\t\t\"qdss-phy-addr\", &qdss_region_phy_addr);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tof_node_put(mem_map_node);\n"
                "\t\t\t\tCAM_ERR(CAM_SMMU,\n"
                "\t\t\t\t\t\"Failed to read qdss phy addr\");\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t}",
                "\t\tif (rc < 0) {\n"
                "\t\t\tof_node_put(child_node);\n"
                "\t\t\tof_node_put(mem_map_node);\n"
                "\t\t\tCAM_ERR(CAM_SMMU, \"IOVA region not found\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\trc = of_property_read_u32(child_node,\n"
                "\t\t\t\"iova-region-start\", &region_start);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tof_node_put(child_node);\n"
                "\t\t\tof_node_put(mem_map_node);\n"
                "\t\t\tCAM_ERR(CAM_SMMU, \"Failed to read iova-region-start\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\trc = of_property_read_u32(child_node,\n"
                "\t\t\t\"iova-region-len\", &region_len);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tof_node_put(child_node);\n"
                "\t\t\tof_node_put(mem_map_node);\n"
                "\t\t\tCAM_ERR(CAM_SMMU, \"Failed to read iova-region-len\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\trc = of_property_read_u32(child_node,\n"
                "\t\t\t\"iova-region-id\", &region_id);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tof_node_put(child_node);\n"
                "\t\t\tof_node_put(mem_map_node);\n"
                "\t\t\tCAM_ERR(CAM_SMMU, \"Failed to read iova-region-id\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (strcmp(region_name, qdss_region_name) == 0) {\n"
                "\t\t\trc = of_property_read_u32(child_node,\n"
                "\t\t\t\t\"qdss-phy-addr\", &qdss_region_phy_addr);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tof_node_put(child_node);\n"
                "\t\t\t\tof_node_put(mem_map_node);\n"
                "\t\t\t\tCAM_ERR(CAM_SMMU,\n"
                "\t\t\t\t\t\"Failed to read qdss phy addr\");\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t}",
            ),
            (
                "\t\t\tif (rc) {\n"
                "\t\t\t\tCAM_ERR(CAM_SMMU,\n"
                "\t\t\t\t\t\"Invalid Discard region specified in IO region, rc=%d\",\n"
                "\t\t\t\t\trc);\n"
                "\t\t\t\tof_node_put(mem_map_node);\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}",
                "\t\t\tif (rc) {\n"
                "\t\t\t\tCAM_ERR(CAM_SMMU,\n"
                "\t\t\t\t\t\"Invalid Discard region specified in IO region, rc=%d\",\n"
                "\t\t\t\t\trc);\n"
                "\t\t\t\tof_node_put(child_node);\n"
                "\t\t\t\tof_node_put(mem_map_node);\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}",
            ),
            (
                "\tif (cb->num_shared_hdl >\n"
                "\t\tCAM_SMMU_SHARED_HDL_MAX) {\n"
                "\t\tCAM_ERR(CAM_CDM, \"Invalid count of client names count=%d\",\n"
                "\t\t\tcb->num_shared_hdl);\n"
                "\t\trc = -EINVAL;\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\t/* set the name of the context bank */\n"
                "\tfor (i = 0; i < cb->num_shared_hdl; i++)\n"
                "\t\trc = of_property_read_string_index(dev->of_node,\n"
                "\t\t\"cam-smmu-label\", i, &cb->name[i]);\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_SMMU,\n"
                "\t\t\t\"Error: failed to read label from sub device\");\n"
                "\t\tgoto cb_init_fail;\n"
                "\t}",
                "\tif (cb->num_shared_hdl <= 0 ||\n"
                "\t\tcb->num_shared_hdl > CAM_SMMU_SHARED_HDL_MAX) {\n"
                "\t\tCAM_ERR(CAM_CDM, \"Invalid count of client names count=%d\",\n"
                "\t\t\tcb->num_shared_hdl);\n"
                "\t\trc = -EINVAL;\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\t/* set the name of the context bank */\n"
                "\tfor (i = 0; i < cb->num_shared_hdl; i++) {\n"
                "\t\trc = of_property_read_string_index(dev->of_node,\n"
                "\t\t\t\"cam-smmu-label\", i, &cb->name[i]);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_SMMU,\n"
                "\t\t\t\t\"Error: failed to read label from sub device\");\n"
                "\t\t\tgoto cb_init_fail;\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\tdbgfileptr = debugfs_create_dir(\"camera_smmu\", NULL);\n"
                "\tif (!dbgfileptr) {\n"
                "\t\tCAM_ERR(CAM_SMMU,\"DebugFS could not create directory!\");\n"
                "\t\trc = -ENOENT;\n"
                "\t\tgoto end;\n"
                "\t}",
                "\tdbgfileptr = debugfs_create_dir(\"camera_smmu\", NULL);\n"
                "\tif (IS_ERR_OR_NULL(dbgfileptr)) {\n"
                "\t\tif (IS_ERR(dbgfileptr) && PTR_ERR(dbgfileptr) == -ENODEV) {\n"
                "\t\t\tCAM_WARN(CAM_SMMU, \"DebugFS not enabled in kernel!\");\n"
                "\t\t} else {\n"
                "\t\t\tCAM_ERR(CAM_SMMU, \"DebugFS could not create directory!\");\n"
                "\t\t\trc = dbgfileptr ? PTR_ERR(dbgfileptr) : -ENOENT;\n"
                "\t\t}\n"
                "\t\tgoto end;\n"
                "\t}",
            ),
            (
                "static int cam_smmu_cb_component_bind(struct device *dev,\n"
                "\tstruct device *master_dev, void *data)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct platform_device *pdev = to_platform_device(dev);\n"
                "\n"
                "\trc = cam_populate_smmu_context_banks(dev, CAM_ARM_SMMU);\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_SMMU, \"Error: populating context banks\");\n"
                "\t\tcam_smmu_release_cb(pdev);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}",
                "static int cam_smmu_cb_component_bind(struct device *dev,\n"
                "\tstruct device *master_dev, void *data)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\trc = cam_populate_smmu_context_banks(dev, CAM_ARM_SMMU);\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_SMMU, \"Error: populating context banks\");\n"
                "\t\treturn rc;\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 15. techpack/camera/drivers/cam_utils/cam_common_util.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_utils/cam_common_util.c",
        "/* COS17_R10_W1A_CAM_COMMON_UTIL_FIX */",
        "cam_common_util.c NULL pointer and zero-length guards",
        [
            (
                "\tint i;\n"
                "\n"
                "\tfor (i = 0; i < num_strings; i++) {\n"
                "\t\tif (strnstr(strings[i], matching_string, strlen(strings[i]))) {",
                "\tint i; /* COS17_R10_W1A_CAM_COMMON_UTIL_FIX */\n"
                "\n"
                "\tif (!strings || !matching_string || !index)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfor (i = 0; i < num_strings; i++) {\n"
                "\t\tif (!strings[i])\n"
                "\t\t\tcontinue;\n"
                "\t\tif (strnstr(strings[i], matching_string, strlen(strings[i]))) {",
            ),
            (
                "\tif (!arr) {\n"
                "\t\tCAM_ERR(CAM_UTIL, \"Null input array\");\n"
                "\t\treturn 0;\n"
                "\t}",
                "\tif (!arr || !num) {\n"
                "\t\tCAM_ERR(CAM_UTIL, \"Null input array\");\n"
                "\t\treturn 0;\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 16. techpack/camera/drivers/cam_utils/cam_compat.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_utils/cam_compat.c",
        "/* COS17_R10_W1A_CAM_COMPAT_FIX */",
        "cam_compat.c NULL/bounds/SCM read error checks in 5.4+ branch",
        [
            (
                "\tof_node = (icp_fw->fw_dev)->of_node;\n"
                "\tmem_node = of_parse_phandle(of_node, \"memory-region\", 0);",
                "\tif (!icp_fw || !icp_fw->fw_dev || !fw_length) /* COS17_R10_W1A_CAM_COMPAT_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tof_node = (icp_fw->fw_dev)->of_node;\n"
                "\tmem_node = of_parse_phandle(of_node, \"memory-region\", 0);",
            ),
            (
                "void cam_unreserve_icp_fw(struct cam_fw_alloc_info *icp_fw, size_t fw_length)\n"
                "{\n"
                "\tiounmap(icp_fw->fw_kva);\n"
                "}",
                "void cam_unreserve_icp_fw(struct cam_fw_alloc_info *icp_fw, size_t fw_length)\n"
                "{\n"
                "\tif (icp_fw && icp_fw->fw_kva) {\n"
                "\t\tiounmap(icp_fw->fw_kva);\n"
                "\t\ticp_fw->fw_kva = NULL;\n"
                "\t}\n"
                "}",
            ),
            (
                "\tif (offset >= CSIPHY_MAX_INSTANCES_PER_PHY) {\n"
                "\t\tCAM_ERR(CAM_CSIPHY, \"Invalid CSIPHY offset\");\n"
                "\t\trc = -EINVAL;\n"
                "\t} else if (qcom_scm_camera_protect_phy_lanes(protect,",
                "\tif (!csiphy_dev || offset < 0 ||\n"
                "\t\toffset >= CSIPHY_MAX_INSTANCES_PER_PHY) {\n"
                "\t\tCAM_ERR(CAM_CSIPHY, \"Invalid CSIPHY offset\");\n"
                "\t\trc = -EINVAL;\n"
                "\t} else if (qcom_scm_camera_protect_phy_lanes(protect,",
            ),
            (
                "void cam_cpastop_scm_write(struct cam_cpas_hw_errata_wa *errata_wa)\n"
                "{\n"
                "\tint reg_val;\n"
                "\n"
                "\tqcom_scm_io_readl(errata_wa->data.reg_info.offset, &reg_val);\n"
                "\treg_val |= errata_wa->data.reg_info.value;\n"
                "\tqcom_scm_io_writel(errata_wa->data.reg_info.offset, reg_val);\n"
                "}",
                "void cam_cpastop_scm_write(struct cam_cpas_hw_errata_wa *errata_wa)\n"
                "{\n"
                "\tint reg_val = 0;\n"
                "\n"
                "\tif (!errata_wa)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (qcom_scm_io_readl(errata_wa->data.reg_info.offset, &reg_val))\n"
                "\t\treturn;\n"
                "\treg_val |= errata_wa->data.reg_info.value;\n"
                "\tqcom_scm_io_writel(errata_wa->data.reg_info.offset, reg_val);\n"
                "}",
            ),
        ],
    )

    # =========================================================================
    # 17. techpack/camera/drivers/cam_utils/cam_debug_util.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_utils/cam_debug_util.c",
        "/* COS17_R10_W1A_CAM_DEBUG_UTIL_FIX */",
        "cam_debug_util.c sysfs store bounds, kstrndup NULL check, and %zu format fixes",
        [
            (
                "\tCAM_INFO(CAM_UTIL, \"Sysfs debug attr name:[%s] buf:[%s] bytes:[%d]\",\n"
                "\t\tattr->attr.name, buf, count);\n"
                "\tlocal_buf = kmemdup(buf, (count + sizeof(char)), GFP_KERNEL);\n"
                "\tlocal_buf_temp = local_buf;\n"
                "\tdriver = strsep(&local_buf, \"#\");\n"
                "\tif (!driver) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Invalid input driver name buf:[%s], count:%d\",\n"
                "\t\t\tbuf, count);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tsetting = strsep(&local_buf, \"=\");\n"
                "\tif (!setting) {\n"
                "\t\tCAM_ERR(CAM_UTIL, \"Invalid input setting buf:[%s], count:%d\",\n"
                "\t\t\tbuf, count);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tvalue_str = strsep(&local_buf, \"=\");\n"
                "\tif (!value_str) {\n"
                "\t\tCAM_ERR(CAM_UTIL, \"Invalid input value buf:[%s], count:%d\",\n"
                "\t\t\tbuf, count);\n"
                "\t\tgoto error;\n"
                "\t}",
                "\tif (!count || count >= PAGE_SIZE) /* COS17_R10_W1A_CAM_DEBUG_UTIL_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tlocal_buf = kstrndup(buf, count, GFP_KERNEL);\n"
                "\tif (!local_buf)\n"
                "\t\treturn -ENOMEM;\n"
                "\tlocal_buf_temp = local_buf;\n"
                "\tCAM_INFO(CAM_UTIL, \"Sysfs debug attr name:[%s] buf:[%s] bytes:[%zu]\",\n"
                "\t\tattr->attr.name, local_buf, count);\n"
                "\tdriver = strsep(&local_buf, \"#\");\n"
                "\tif (!driver) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Invalid input driver name buf:[%s], count:%zu\",\n"
                "\t\t\tbuf, count);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tsetting = strsep(&local_buf, \"=\");\n"
                "\tif (!setting) {\n"
                "\t\tCAM_ERR(CAM_UTIL, \"Invalid input setting buf:[%s], count:%zu\",\n"
                "\t\t\tbuf, count);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tvalue_str = strsep(&local_buf, \"=\");\n"
                "\tif (!value_str) {\n"
                "\t\tCAM_ERR(CAM_UTIL, \"Invalid input value buf:[%s], count:%zu\",\n"
                "\t\t\tbuf, count);\n"
                "\t\tgoto error;\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 18. techpack/camera/drivers/cam_utils/cam_io_util.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_utils/cam_io_util.c",
        "/* COS17_R10_W1A_CAM_IO_UTIL_FIX */",
        "cam_io_util.c scnprintf accumulation in cam_io_dump",
        [
            (
                "\tchar          line_str[128];\n"
                "\tchar         *p_str;\n"
                "\tint           i;\n"
                "\tuint32_t      data;\n"
                "\n"
                "\tCAM_DBG(CAM_IO_ACCESS, \"addr=%pK offset=0x%x size=%d\",\n"
                "\t\tbase_addr, start_offset, size);\n"
                "\n"
                "\tif (!base_addr || (size <= 0))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tline_str[0] = '\\0';\n"
                "\tp_str = line_str;\n"
                "\tfor (i = 0; i < size; i++) {\n"
                "\t\tif (i % NUM_REGISTER_PER_LINE == 0) {\n"
                "\t\t\tsnprintf(p_str, 12, \"0x%08x: \",\n"
                "\t\t\t\tREG_OFFSET(start_offset, i));\n"
                "\t\t\tp_str += 11;\n"
                "\t\t}\n"
                "\t\tdata = readl_relaxed(base_addr + REG_OFFSET(start_offset, i));\n"
                "\t\tsnprintf(p_str, 10, \"%08x  \", data);\n"
                "\t\tp_str += 9;\n"
                "\t\tif ((i + 1) % NUM_REGISTER_PER_LINE == 0) {\n"
                "\t\t\tCAM_ERR(CAM_IO_ACCESS, \"%s\", line_str);\n"
                "\t\t\tline_str[0] = '\\0';\n"
                "\t\t\tp_str = line_str;\n"
                "\t\t}\n"
                "\t}",
                "\tchar          line_str[128]; /* COS17_R10_W1A_CAM_IO_UTIL_FIX */\n"
                "\tsize_t        pos = 0;\n"
                "\tint           i;\n"
                "\tuint32_t      data;\n"
                "\n"
                "\tCAM_DBG(CAM_IO_ACCESS, \"addr=%pK offset=0x%x size=%d\",\n"
                "\t\tbase_addr, start_offset, size);\n"
                "\n"
                "\tif (!base_addr || (size <= 0))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tline_str[0] = '\\0';\n"
                "\tfor (i = 0; i < size; i++) {\n"
                "\t\tif (i % NUM_REGISTER_PER_LINE == 0)\n"
                "\t\t\tpos += scnprintf(line_str + pos,\n"
                "\t\t\t\tsizeof(line_str) - pos, \"0x%08x: \",\n"
                "\t\t\t\tREG_OFFSET(start_offset, i));\n"
                "\t\tdata = readl_relaxed(base_addr + REG_OFFSET(start_offset, i));\n"
                "\t\tpos += scnprintf(line_str + pos, sizeof(line_str) - pos,\n"
                "\t\t\t\"%08x  \", data);\n"
                "\t\tif ((i + 1) % NUM_REGISTER_PER_LINE == 0) {\n"
                "\t\t\tCAM_ERR(CAM_IO_ACCESS, \"%s\", line_str);\n"
                "\t\t\tline_str[0] = '\\0';\n"
                "\t\t\tpos = 0;\n"
                "\t\t}\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 19. techpack/camera/drivers/cam_utils/cam_packet_util.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_utils/cam_packet_util.c",
        "/* COS17_R10_W1A_CAM_PACKET_UTIL_FIX */",
        "cam_packet_util.c packet/patch/blob bounds, ref leaks, and error return fixes",
        [
            (
                "\tpatch_desc = (struct cam_patch_desc *)\n"
                "\t\t\t((uint32_t *) &packet->payload +\n"
                "\t\t\tpacket->patch_offset/4);\n"
                "\n"
                "\tCAM_INFO(CAM_UTIL, \"Total num of patches : %d\",",
                "\tif (!packet || !packet->num_patches) /* COS17_R10_W1A_CAM_PACKET_UTIL_FIX */\n"
                "\t\treturn;\n"
                "\n"
                "\tpatch_desc = (struct cam_patch_desc *)\n"
                "\t\t\t((uint32_t *) &packet->payload +\n"
                "\t\t\tpacket->patch_offset/4);\n"
                "\n"
                "\tCAM_INFO(CAM_UTIL, \"Total num of patches : %d\",",
            ),
            (
                "\t\trc = cam_mem_get_cpu_buf(patch_desc[i].dst_buf_hdl,\n"
                "\t\t\t&cpu_addr, &dst_buf_len);\n"
                "\t\tif (rc < 0 || !cpu_addr || (dst_buf_len == 0)) {\n"
                "\t\t\tCAM_ERR(CAM_UTIL, \"unable to get dst buf address\");\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\n"
                "\t\tdst_cpu_addr = (uint32_t *)cpu_addr;\n"
                "\t\tdst_cpu_addr = (uint32_t *)((uint8_t *)dst_cpu_addr +\n"
                "\t\t\tpatch_desc[i].dst_offset);\n"
                "\t\tvalue = *((uint64_t *)dst_cpu_addr);",
                "\t\trc = cam_mem_get_cpu_buf(patch_desc[i].dst_buf_hdl,\n"
                "\t\t\t&cpu_addr, &dst_buf_len);\n"
                "\t\tif (rc < 0 || !cpu_addr || (dst_buf_len == 0)) {\n"
                "\t\t\tCAM_ERR(CAM_UTIL, \"unable to get dst buf address\");\n"
                "\t\t\tif (!rc)\n"
                "\t\t\t\tcam_mem_put_cpu_buf(patch_desc[i].dst_buf_hdl);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\n"
                "\t\tif ((dst_buf_len < sizeof(uint64_t)) ||\n"
                "\t\t\t((size_t)patch_desc[i].dst_offset >\n"
                "\t\t\t(dst_buf_len - sizeof(uint64_t)))) {\n"
                "\t\t\tCAM_ERR(CAM_UTIL, \"Invalid dst buf patch offset %u len %zu\",\n"
                "\t\t\t\tpatch_desc[i].dst_offset, dst_buf_len);\n"
                "\t\t\tcam_mem_put_cpu_buf(patch_desc[i].dst_buf_hdl);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\n"
                "\t\tdst_cpu_addr = (uint32_t *)cpu_addr;\n"
                "\t\tdst_cpu_addr = (uint32_t *)((uint8_t *)dst_cpu_addr +\n"
                "\t\t\tpatch_desc[i].dst_offset);\n"
                "\t\tvalue = *((uint64_t *)dst_cpu_addr);",
            ),
            (
                "\tmemset(tbl, 0, CAM_UNIQUE_SRC_HDL_MAX *\n"
                "\t\tsizeof(struct cam_patch_unique_src_buf_tbl));\n"
                "\n"
                "\t/* process patch descriptor */",
                "\tif (!packet)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmemset(tbl, 0, CAM_UNIQUE_SRC_HDL_MAX *\n"
                "\t\tsizeof(struct cam_patch_unique_src_buf_tbl));\n"
                "\n"
                "\t/* process patch descriptor */",
            ),
            (
                "\t\trc = cam_mem_get_cpu_buf(patch_desc[i].dst_buf_hdl,\n"
                "\t\t\t&cpu_addr, &dst_buf_len);\n"
                "\t\tif (rc < 0 || !cpu_addr || (dst_buf_len == 0)) {\n"
                "\t\t\tCAM_ERR(CAM_UTIL, \"unable to get dst buf address\");\n"
                "\t\t\treturn rc;\n"
                "\t\t}",
                "\t\trc = cam_mem_get_cpu_buf(patch_desc[i].dst_buf_hdl,\n"
                "\t\t\t&cpu_addr, &dst_buf_len);\n"
                "\t\tif (rc < 0 || !cpu_addr || (dst_buf_len == 0)) {\n"
                "\t\t\tCAM_ERR(CAM_UTIL, \"unable to get dst buf address\");\n"
                "\t\t\tif (!rc) {\n"
                "\t\t\t\tcam_mem_put_cpu_buf(patch_desc[i].dst_buf_hdl);\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t\treturn rc;\n"
                "\t\t}",
            ),
            (
                "\trc = cam_mem_get_cpu_buf(cmd_buf->mem_handle, &cpu_addr, &buf_size);\n"
                "\tif (rc || !cpu_addr || (buf_size == 0)) {\n"
                "\t\tCAM_ERR(CAM_UTIL, \"Failed in Get cpu addr, rc=%d, cpu_addr=%pK\",\n"
                "\t\t\trc, (void *)cpu_addr);\n"
                "\t\treturn rc;\n"
                "\t}",
                "\trc = cam_mem_get_cpu_buf(cmd_buf->mem_handle, &cpu_addr, &buf_size);\n"
                "\tif (rc || !cpu_addr || (buf_size == 0)) {\n"
                "\t\tCAM_ERR(CAM_UTIL, \"Failed in Get cpu addr, rc=%d, cpu_addr=%pK\",\n"
                "\t\t\trc, (void *)cpu_addr);\n"
                "\t\tif (!rc) {\n"
                "\t\t\tcam_mem_put_cpu_buf(cmd_buf->mem_handle);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t}\n"
                "\t\treturn rc;\n"
                "\t}",
            ),
            (
                "\twhile (len_read < cmd_buf->length) {\n"
                "\t\tblob_type =",
                "\twhile (len_read < cmd_buf->length) {\n"
                "\t\tif ((cmd_buf->length - len_read) < sizeof(uint32_t)) {\n"
                "\t\t\tCAM_ERR(CAM_UTIL, \"Truncated blob header len_read=%u total=%u\",\n"
                "\t\t\t\tlen_read, cmd_buf->length);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\tblob_type =",
            ),
            (
                "\t\tif (len_read + blob_block_size > cmd_buf->length) {",
                "\t\tif (blob_block_size < sizeof(uint32_t) ||\n"
                "\t\t\tblob_block_size > (cmd_buf->length - len_read)) {",
            ),
        ],
    )

    # =========================================================================
    # 20. techpack/camera/drivers/cam_utils/cam_soc_icc.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_utils/cam_soc_icc.c",
        "/* COS17_R10_W1A_CAM_SOC_ICC_FIX */",
        "cam_soc_icc.c NULL guards across bus client register/unregister/update APIs",
        [
            (
                "\tstruct cam_soc_bus_client *bus_client =\n"
                "\t\t(struct cam_soc_bus_client *) client;\n"
                "\tstruct cam_soc_bus_client_data *bus_client_data =\n"
                "\t\t(struct cam_soc_bus_client_data *) bus_client->client_data;\n"
                "\n"
                "\tif (idx >= bus_client->common_data->num_usecases) {",
                "\tstruct cam_soc_bus_client *bus_client; /* COS17_R10_W1A_CAM_SOC_ICC_FIX */\n"
                "\tstruct cam_soc_bus_client_data *bus_client_data;\n"
                "\n"
                "\tif (!client)\n"
                "\t\treturn -EINVAL;\n"
                "\tbus_client = (struct cam_soc_bus_client *)client;\n"
                "\tif (!bus_client->client_data || !bus_client->common_data)\n"
                "\t\treturn -EINVAL;\n"
                "\tbus_client_data = (struct cam_soc_bus_client_data *)bus_client->client_data;\n"
                "\n"
                "\tif (idx >= bus_client->common_data->num_usecases) {",
            ),
            (
                "\tstruct cam_soc_bus_client *bus_client =\n"
                "\t\t(struct cam_soc_bus_client *) client;\n"
                "\tstruct cam_soc_bus_client_data *bus_client_data =\n"
                "\t\t(struct cam_soc_bus_client_data *) bus_client->client_data;\n"
                "\tint rc = 0;",
                "\tstruct cam_soc_bus_client *bus_client;\n"
                "\tstruct cam_soc_bus_client_data *bus_client_data;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!client)\n"
                "\t\treturn -EINVAL;\n"
                "\tbus_client = (struct cam_soc_bus_client *)client;\n"
                "\tif (!bus_client->client_data || !bus_client->common_data)\n"
                "\t\treturn -EINVAL;\n"
                "\tbus_client_data = (struct cam_soc_bus_client_data *)bus_client->client_data;",
            ),
            (
                "\tstruct cam_soc_bus_client_data *bus_client_data = NULL;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tbus_client = kzalloc(sizeof(struct cam_soc_bus_client), GFP_KERNEL);",
                "\tstruct cam_soc_bus_client_data *bus_client_data = NULL;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!pdev || !client || !common_data)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tbus_client = kzalloc(sizeof(struct cam_soc_bus_client), GFP_KERNEL);",
            ),
            (
                "void cam_soc_bus_client_unregister(void **client)\n"
                "{\n"
                "\tstruct cam_soc_bus_client *bus_client =\n"
                "\t\t(struct cam_soc_bus_client *) (*client);\n"
                "\tstruct cam_soc_bus_client_data *bus_client_data =\n"
                "\t\t(struct cam_soc_bus_client_data *) bus_client->client_data;\n"
                "\n"
                "\ticc_put(bus_client_data->icc_data);\n"
                "\tkfree(bus_client_data);\n"
                "\tbus_client->client_data = NULL;\n"
                "\tkfree(bus_client);\n"
                "\t*client = NULL;\n"
                "\n"
                "}",
                "void cam_soc_bus_client_unregister(void **client)\n"
                "{\n"
                "\tstruct cam_soc_bus_client *bus_client;\n"
                "\tstruct cam_soc_bus_client_data *bus_client_data;\n"
                "\n"
                "\tif (!client || !*client)\n"
                "\t\treturn;\n"
                "\tbus_client = (struct cam_soc_bus_client *)(*client);\n"
                "\tif (!bus_client->client_data) {\n"
                "\t\tkfree(bus_client);\n"
                "\t\t*client = NULL;\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tbus_client_data = (struct cam_soc_bus_client_data *)bus_client->client_data;\n"
                "\n"
                "\ticc_put(bus_client_data->icc_data);\n"
                "\tkfree(bus_client_data);\n"
                "\tbus_client->client_data = NULL;\n"
                "\tkfree(bus_client);\n"
                "\t*client = NULL;\n"
                "}",
            ),
        ],
    )

    # =========================================================================
    # 21. techpack/camera/drivers/cam_utils/cam_soc_util.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_utils/cam_soc_util.c",
        "/* COS17_R10_W1A_CAM_SOC_UTIL_FIX */",
        "cam_soc_util.c clk/gpio/rgltr/DT bounds, resource unwind, and reg dump overflow/OOB fixes",
        [
            (
                "\tif (!soc_info || (clk_idx < 0) || (clk_idx >= CAM_SOC_MAX_CLK)) {\n"
                "\t\tCAM_ERR(CAM_UTIL, \"Invalid src_clk_idx: %d\", clk_idx);\n"
                "\t\t*clk_lvl = -1;\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tif (!clk_lvl) /* COS17_R10_W1A_CAM_SOC_UTIL_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!soc_info || (clk_idx < 0) || (clk_idx >= CAM_SOC_MAX_CLK) ||\n"
                "\t\tIS_ERR_OR_NULL(soc_info->clk[clk_idx])) {\n"
                "\t\tCAM_ERR(CAM_UTIL, \"Invalid src_clk_idx: %d\", clk_idx);\n"
                "\t\t*clk_lvl = -1;\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
            ),
            (
                "\tif (!soc_info->dentry) {\n"
                "\t\tCAM_DBG(CAM_UTIL, \"Debugfs entry for %s already exist\",\n"
                "\t\t\tsoc_info->dev_name);\n"
                "\t\tgoto end;\n"
                "\t}",
                "\tif (soc_info->dentry) {\n"
                "\t\tCAM_DBG(CAM_UTIL, \"Debugfs entry for %s already exist\",\n"
                "\t\t\tsoc_info->dev_name);\n"
                "\t\tgoto end;\n"
                "\t}",
            ),
            (
                "\tdbgfileptr = debugfs_create_dir(debugfs_dir_name, NULL);\n"
                "\tif (!dbgfileptr) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\"DebugFS could not create directory!\");\n"
                "\t\trc = -ENOENT;\n"
                "\t\tgoto end;\n"
                "\t}",
                "\tdbgfileptr = debugfs_create_dir(debugfs_dir_name, NULL);\n"
                "\tif (IS_ERR_OR_NULL(dbgfileptr)) {\n"
                "\t\tif (IS_ERR(dbgfileptr) && PTR_ERR(dbgfileptr) == -ENODEV) {\n"
                "\t\t\tCAM_WARN(CAM_UTIL, \"DebugFS not enabled in kernel!\");\n"
                "\t\t} else {\n"
                "\t\t\tCAM_ERR(CAM_UTIL, \"DebugFS could not create directory!\");\n"
                "\t\t\trc = dbgfileptr ? PTR_ERR(dbgfileptr) : -ENOENT;\n"
                "\t\t}\n"
                "\t\tgoto end;\n"
                "\t}",
            ),
            (
                "\tdebugfs_remove_recursive(soc_info->dentry);\n"
                "}",
                "\tdebugfs_remove_recursive(soc_info->dentry);\n"
                "\tsoc_info->dentry = NULL;\n"
                "}",
            ),
            (
                "\tif (is_src) {\n"
                "\t\tclk = soc_info->clk[index];\n"
                "\t\tclk_rate = clk_get_rate(clk);\n"
                "\t}\n"
                "\telse {\n"
                "\t\trc = cam_soc_util_get_clk_level_to_apply(soc_info, clk_level,\n"
                "\t\t\t&apply_level);\n"
                "\t\tif (rc)\n"
                "\t\t\treturn rc;\n"
                "\t\tif(soc_info->clk_rate[apply_level][index] > 0) {\n"
                "\t\t\t\tclk = soc_info->clk[index];\n"
                "\t\t\t\tclk_rate = clk_get_rate(clk);\n"
                "\t\t}\n"
                "\t}",
                "\tif (!soc_info || index < 0 || index >= CAM_SOC_MAX_CLK)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (is_src) {\n"
                "\t\tclk = soc_info->clk[index];\n"
                "\t\tif (!IS_ERR_OR_NULL(clk))\n"
                "\t\t\tclk_rate = clk_get_rate(clk);\n"
                "\t} else {\n"
                "\t\trc = cam_soc_util_get_clk_level_to_apply(soc_info, clk_level,\n"
                "\t\t\t&apply_level);\n"
                "\t\tif (rc)\n"
                "\t\t\treturn 0;\n"
                "\t\tif (soc_info->clk_rate[apply_level][index] > 0) {\n"
                "\t\t\tclk = soc_info->clk[index];\n"
                "\t\t\tif (!IS_ERR_OR_NULL(clk))\n"
                "\t\t\t\tclk_rate = clk_get_rate(clk);\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "int cam_soc_util_get_clk_rate(struct clk *clk, const char *clk_name,\n"
                "\tuint32_t *clk_rate)\n"
                "{\n"
                "\tuint32_t clk_rate_round;\n"
                "\n"
                "\tclk_rate_round = clk_get_rate(clk);\n"
                "\tif (clk_rate_round < 0) {\n"
                "\t\tCAM_ERR(CAM_UTIL, \"get_rate failed on %s\", clk_name);\n"
                "\t\treturn clk_rate_round;\n"
                "\t}\n"
                "\n"
                "\t*clk_rate = clk_rate_round;",
                "int cam_soc_util_get_clk_rate(struct clk *clk, const char *clk_name,\n"
                "\tuint32_t *clk_rate)\n"
                "{\n"
                "\tunsigned long clk_rate_round;\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(clk) || !clk_rate)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tclk_rate_round = clk_get_rate(clk);\n"
                "\t*clk_rate = (uint32_t)clk_rate_round;",
            ),
            (
                "\tif (clk_level_override && clk_rate)\n"
                "\t\tclk_rate =\n"
                "\t\t\tsoc_info->clk_rate[clk_level_override][src_clk_idx];",
                "\tif (clk_level_override && clk_level_override < CAM_MAX_VOTE &&\n"
                "\t\tclk_rate)\n"
                "\t\tclk_rate =\n"
                "\t\t\tsoc_info->clk_rate[clk_level_override][src_clk_idx];",
            ),
            (
                "\t\tif (scl_clk_idx < 0) {\n"
                "\t\t\tCAM_DBG(CAM_UTIL, \"Scl clk index invalid\");\n"
                "\t\t\tcontinue;\n"
                "\t\t}",
                "\t\tif (scl_clk_idx < 0 || scl_clk_idx >= CAM_SOC_MAX_CLK) {\n"
                "\t\t\tCAM_DBG(CAM_UTIL, \"Scl clk index invalid\");\n"
                "\t\t\tcontinue;\n"
                "\t\t}",
            ),
            (
                "\tif (!soc_info || !clk_name || !clk) {",
                "\tif (!soc_info || !soc_info->dev || !clk_name || !clk ||\n"
                "\t\t!clk_index || !clk_rate) {",
            ),
            (
                "\t\tif (val_array[i] >= gpio_array_size) {\n"
                "\t\t\tCAM_ERR(CAM_UTIL, \"gpio req tbl index %d invalid\",\n"
                "\t\t\t\tval_array[i]);\n"
                "\t\t\tgoto free_gpio_req_tbl;\n"
                "\t\t}",
                "\t\tif (val_array[i] >= gpio_array_size) {\n"
                "\t\t\tCAM_ERR(CAM_UTIL, \"gpio req tbl index %d invalid\",\n"
                "\t\t\t\tval_array[i]);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto free_gpio_req_tbl;\n"
                "\t\t}",
            ),
            (
                "free_gpio_req_tbl:\n"
                "\tkfree(gconf->cam_gpio_req_tbl);\n"
                "free_val_array:",
                "free_gpio_req_tbl:\n"
                "\tkfree(gconf->cam_gpio_req_tbl);\n"
                "\tgconf->cam_gpio_req_tbl = NULL;\n"
                "free_val_array:",
            ),
            (
                "\tif (!gconf->cam_gpio_common_tbl) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto free_gpio_array;\n"
                "\t}",
                "\tif (!gconf->cam_gpio_common_tbl) {\n"
                "\t\tkfree(gconf->cam_gpio_req_tbl);\n"
                "\t\tgconf->cam_gpio_req_tbl = NULL;\n"
                "\t\tgconf->cam_gpio_req_tbl_size = 0;\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto free_gpio_array;\n"
                "\t}",
            ),
            (
                "\tif (count != -EINVAL) {\n"
                "\t\tif (count <= 0) {\n"
                "\t\t\tCAM_ERR(CAM_UTIL, \"no regulators found\");\n"
                "\t\t\tcount = 0;\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}",
                "\tif (count != -EINVAL) {\n"
                "\t\tif (count <= 0 || count > CAM_SOC_MAX_REGULATOR) {\n"
                "\t\t\tCAM_ERR(CAM_UTIL, \"invalid regulator count %d\", count);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}",
            ),
            (
                "\tcount = of_property_count_strings(of_node, \"reg-names\");\n"
                "\tif (count <= 0) {",
                "\tcount = of_property_count_strings(of_node, \"reg-names\");\n"
                "\tif (count > CAM_SOC_MAX_BLOCK) {\n"
                "\t\tCAM_ERR(CAM_UTIL, \"invalid reg-names count %d\", count);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (count <= 0) {",
            ),
            (
                "\t\tif (!soc_info->reg_map[i].mem_base) {\n"
                "\t\t\tCAM_ERR(CAM_UTIL, \"i= %d base NULL\", i);\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tgoto unmap_base;\n"
                "\t\t}",
                "\t\tif (!soc_info->reg_map[i].mem_base) {\n"
                "\t\t\tCAM_ERR(CAM_UTIL, \"i= %d base NULL\", i);\n"
                "\t\t\tif (soc_info->reserve_mem)\n"
                "\t\t\t\trelease_mem_region(soc_info->mem_block[i]->start,\n"
                "\t\t\t\t\tresource_size(soc_info->mem_block[i]));\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tgoto unmap_base;\n"
                "\t\t}",
            ),
            (
                "\t\tif (soc_info->rgltr_name[i] == NULL) {\n"
                "\t\t\tCAM_ERR(CAM_UTIL, \"can't find regulator name\");\n"
                "\t\t\tgoto put_regulator;\n"
                "\t\t}",
                "\t\tif (soc_info->rgltr_name[i] == NULL) {\n"
                "\t\t\tCAM_ERR(CAM_UTIL, \"can't find regulator name\");\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto put_regulator;\n"
                "\t\t}",
            ),
            (
                "\t\tif (soc_info->rgltr[i]) {\n"
                "\t\t\tregulator_disable(soc_info->rgltr[i]);\n"
                "\t\t\tregulator_put(soc_info->rgltr[i]);\n"
                "\t\t\tsoc_info->rgltr[i] = NULL;\n"
                "\t\t}",
                "\t\tif (soc_info->rgltr[i]) {\n"
                "\t\t\tregulator_put(soc_info->rgltr[i]);\n"
                "\t\t\tsoc_info->rgltr[i] = NULL;\n"
                "\t\t}",
            ),
            (
                "\t\tiounmap(soc_info->reg_map[i].mem_base);\n"
                "\t\tsoc_info->reg_map[i].mem_base = NULL;\n"
                "\t\tsoc_info->reg_map[i].size = 0;\n"
                "\t}\n"
                "\n"
                "\treturn rc;",
                "\t\tiounmap(soc_info->reg_map[i].mem_base);\n"
                "\t\tsoc_info->reg_map[i].mem_base = NULL;\n"
                "\t\tsoc_info->reg_map[i].size = 0;\n"
                "\t}\n"
                "\tsoc_info->num_reg_map = 0;\n"
                "\n"
                "\treturn rc;",
            ),
            (
                "\tfor (i = soc_info->num_clk - 1; i >= 0; i--) {\n"
                "\t\tclk_put(soc_info->clk[i]);\n"
                "\t\tsoc_info->clk[i] = NULL;\n"
                "\t}\n"
                "\n"
                "\tfor (i = soc_info->num_rgltr - 1; i >= 0; i--) {\n"
                "\t\tif (soc_info->rgltr[i]) {\n"
                "\t\t\tregulator_put(soc_info->rgltr[i]);\n"
                "\t\t\tsoc_info->rgltr[i] = NULL;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tfor (i = soc_info->num_reg_map - 1; i >= 0; i--) {\n"
                "\t\tiounmap(soc_info->reg_map[i].mem_base);\n"
                "\t\tsoc_info->reg_map[i].mem_base = NULL;\n"
                "\t\tsoc_info->reg_map[i].size = 0;\n"
                "\t}\n"
                "\n"
                "\tif (soc_info->irq_line) {\n"
                "\t\tdisable_irq(soc_info->irq_line->start);\n"
                "\t\tdevm_free_irq(soc_info->dev,\n"
                "\t\t\tsoc_info->irq_line->start, soc_info->irq_data);\n"
                "\t}\n"
                "\n"
                "\tif (soc_info->pinctrl_info.pinctrl)\n"
                "\t\tdevm_pinctrl_put(soc_info->pinctrl_info.pinctrl);",
                "\tfor (i = soc_info->num_clk - 1; i >= 0; i--) {\n"
                "\t\tif (soc_info->clk[i]) {\n"
                "\t\t\tclk_put(soc_info->clk[i]);\n"
                "\t\t\tsoc_info->clk[i] = NULL;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tfor (i = soc_info->num_rgltr - 1; i >= 0; i--) {\n"
                "\t\tif (soc_info->rgltr[i]) {\n"
                "\t\t\tregulator_put(soc_info->rgltr[i]);\n"
                "\t\t\tsoc_info->rgltr[i] = NULL;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tfor (i = soc_info->num_reg_map - 1; i >= 0; i--) {\n"
                "\t\tif (soc_info->reserve_mem && soc_info->mem_block[i])\n"
                "\t\t\trelease_mem_region(soc_info->mem_block[i]->start,\n"
                "\t\t\t\tresource_size(soc_info->mem_block[i]));\n"
                "\t\tif (soc_info->reg_map[i].mem_base)\n"
                "\t\t\tiounmap(soc_info->reg_map[i].mem_base);\n"
                "\t\tsoc_info->reg_map[i].mem_base = NULL;\n"
                "\t\tsoc_info->reg_map[i].size = 0;\n"
                "\t}\n"
                "\tsoc_info->num_reg_map = 0;\n"
                "\n"
                "\tif (soc_info->irq_line) {\n"
                "\t\tdisable_irq(soc_info->irq_line->start);\n"
                "\t\tdevm_free_irq(soc_info->dev,\n"
                "\t\t\tsoc_info->irq_line->start, soc_info->irq_data);\n"
                "\t}\n"
                "\n"
                "\tif (soc_info->pinctrl_info.pinctrl) {\n"
                "\t\tdevm_pinctrl_put(soc_info->pinctrl_info.pinctrl);\n"
                "\t\tsoc_info->pinctrl_info.pinctrl = NULL;\n"
                "\t\tsoc_info->pinctrl_info.gpio_state_active = NULL;\n"
                "\t\tsoc_info->pinctrl_info.gpio_state_suspend = NULL;\n"
                "\t}",
            ),
            (
                "\tvoid __iomem     *base_addr = NULL;\n"
                "\n"
                "\tCAM_DBG(CAM_UTIL, \"base_idx %u size=%d\", base_index, size);\n"
                "\n"
                "\tif (!soc_info || base_index >= soc_info->num_reg_map ||\n"
                "\t\tsize <= 0 || (offset + size) >=\n"
                "\t\tCAM_SOC_GET_REG_MAP_SIZE(soc_info, base_index))\n"
                "\t\treturn -EINVAL;",
                "\tvoid __iomem     *base_addr = NULL;\n"
                "\tsize_t            map_size;\n"
                "\n"
                "\tCAM_DBG(CAM_UTIL, \"base_idx %u size=%d\", base_index, size);\n"
                "\n"
                "\tif (!soc_info || base_index >= soc_info->num_reg_map ||\n"
                "\t\tsize <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmap_size = CAM_SOC_GET_REG_MAP_SIZE(soc_info, base_index);\n"
                "\tif ((size_t)offset >= map_size ||\n"
                "\t\t(size_t)size > (map_size - (size_t)offset) / 4)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\tint         i = 0, rc = 0;\n"
                "\tuint32_t    write_idx = 0;\n"
                "\n"
                "\tif (!soc_info || !dump_out_buf || !reg_read || !cmd_buf_end) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Invalid input args soc_info: %pK, dump_out_buffer: %pK reg_read: %pK cmd_buf_end: %pK\",\n"
                "\t\t\tsoc_info, dump_out_buf, reg_read, cmd_buf_end);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tif ((reg_read->num_values) && ((reg_read->num_values > U32_MAX / 2) ||\n"
                "\t\t(sizeof(uint32_t) > ((U32_MAX -\n"
                "\t\tsizeof(struct cam_reg_dump_out_buffer) -\n"
                "\t\tdump_out_buf->bytes_written) /\n"
                "\t\t(reg_read->num_values * 2))))) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Integer Overflow bytes_written: [%u] num_values: [%u]\",\n"
                "\t\t\tdump_out_buf->bytes_written, reg_read->num_values);\n"
                "\t\trc = -EOVERFLOW;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tif ((cmd_buf_end - (uintptr_t)dump_out_buf) <=\n"
                "\t\t(uintptr_t)(sizeof(struct cam_reg_dump_out_buffer)\n"
                "\t\t- sizeof(uint32_t) + dump_out_buf->bytes_written +\n"
                "\t\t(reg_read->num_values * 2 * sizeof(uint32_t)))) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Insufficient space in out buffer num_values: [%d] cmd_buf_end: %pK dump_out_buf: %pK\",\n"
                "\t\t\treg_read->num_values, cmd_buf_end,\n"
                "\t\t\t(uintptr_t)dump_out_buf);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\twrite_idx = dump_out_buf->bytes_written / sizeof(uint32_t);\n"
                "\tfor (i = 0; i < reg_read->num_values; i++) {\n"
                "\t\tif ((reg_read->offset + (i * sizeof(uint32_t))) >\n"
                "\t\t\t(uint32_t)soc_info->reg_map[base_idx].size) {\n"
                "\t\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\t\"Reg offset out of range, offset: 0x%X reg_map size: 0x%X\",\n"
                "\t\t\t\t(reg_read->offset + (i * sizeof(uint32_t))),\n"
                "\t\t\t\t(uint32_t)soc_info->reg_map[base_idx].size);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}",
                "\tint         i = 0, rc = 0;\n"
                "\tuint32_t    write_idx = 0;\n"
                "\tsize_t      avail, hdr_bytes, data_bytes, reg_map_size, reg_offset;\n"
                "\n"
                "\tif (!soc_info || !dump_out_buf || !reg_read || !cmd_buf_end ||\n"
                "\t\tbase_idx >= soc_info->num_reg_map ||\n"
                "\t\tcmd_buf_end <= (uintptr_t)dump_out_buf ||\n"
                "\t\t(dump_out_buf->bytes_written % sizeof(uint32_t))) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Invalid input args soc_info: %pK, dump_out_buffer: %pK reg_read: %pK cmd_buf_end: %pK\",\n"
                "\t\t\tsoc_info, dump_out_buf, reg_read, cmd_buf_end);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tif (reg_read->num_values > (SIZE_MAX / (2 * sizeof(uint32_t)))) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Integer Overflow bytes_written: [%u] num_values: [%u]\",\n"
                "\t\t\tdump_out_buf->bytes_written, reg_read->num_values);\n"
                "\t\trc = -EOVERFLOW;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tavail = cmd_buf_end - (uintptr_t)dump_out_buf;\n"
                "\thdr_bytes = offsetof(struct cam_reg_dump_out_buffer, dump_data);\n"
                "\tdata_bytes = (size_t)reg_read->num_values * 2 * sizeof(uint32_t);\n"
                "\tif (avail < hdr_bytes ||\n"
                "\t\t(size_t)dump_out_buf->bytes_written > avail - hdr_bytes ||\n"
                "\t\tdata_bytes > avail - hdr_bytes - (size_t)dump_out_buf->bytes_written) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Insufficient space in out buffer num_values: [%d] cmd_buf_end: %pK dump_out_buf: %pK\",\n"
                "\t\t\treg_read->num_values, cmd_buf_end,\n"
                "\t\t\t(uintptr_t)dump_out_buf);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\treg_map_size = soc_info->reg_map[base_idx].size;\n"
                "\twrite_idx = dump_out_buf->bytes_written / sizeof(uint32_t);\n"
                "\tfor (i = 0; i < reg_read->num_values; i++) {\n"
                "\t\treg_offset = (size_t)reg_read->offset +\n"
                "\t\t\t((size_t)i * sizeof(uint32_t));\n"
                "\t\tif (reg_map_size < sizeof(uint32_t) ||\n"
                "\t\t\treg_offset > reg_map_size - sizeof(uint32_t)) {\n"
                "\t\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\t\"Reg offset out of range, offset: 0x%zx reg_map size: 0x%zx\",\n"
                "\t\t\t\treg_offset, reg_map_size);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}",
            ),
            (
                "\tint        i = 0, rc = 0;\n"
                "\tuint32_t   write_idx = 0;\n"
                "\n"
                "\tif (!soc_info || !dump_out_buf || !dmi_read || !cmd_buf_end) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Invalid input args soc_info: %pK, dump_out_buffer: %pK\",\n"
                "\t\t\tsoc_info, dump_out_buf);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tif (dmi_read->num_pre_writes > CAM_REG_DUMP_DMI_CONFIG_MAX ||\n"
                "\t\tdmi_read->num_post_writes > CAM_REG_DUMP_DMI_CONFIG_MAX) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Invalid number of requested writes, pre: %d post: %d\",\n"
                "\t\t\tdmi_read->num_pre_writes, dmi_read->num_post_writes);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tif ((dmi_read->num_pre_writes + dmi_read->dmi_data_read.num_values)\n"
                "\t\t&& ((dmi_read->num_pre_writes > U32_MAX / 2) ||\n"
                "\t\t(dmi_read->dmi_data_read.num_values > U32_MAX / 2) ||\n"
                "\t\t((dmi_read->num_pre_writes * 2) > U32_MAX -\n"
                "\t\t(dmi_read->dmi_data_read.num_values * 2)) ||\n"
                "\t\t(sizeof(uint32_t) > ((U32_MAX -\n"
                "\t\tsizeof(struct cam_reg_dump_out_buffer) -\n"
                "\t\tdump_out_buf->bytes_written) / ((dmi_read->num_pre_writes +\n"
                "\t\tdmi_read->dmi_data_read.num_values) * 2))))) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Integer Overflow bytes_written: [%u] num_pre_writes: [%u] num_values: [%u]\",\n"
                "\t\t\tdump_out_buf->bytes_written, dmi_read->num_pre_writes,\n"
                "\t\t\tdmi_read->dmi_data_read.num_values);\n"
                "\t\trc = -EOVERFLOW;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tif ((cmd_buf_end - (uintptr_t)dump_out_buf) <=\n"
                "\t\t(uintptr_t)(\n"
                "\t\tsizeof(struct cam_reg_dump_out_buffer) - sizeof(uint32_t) +\n"
                "\t\t(dump_out_buf->bytes_written +\n"
                "\t\t(dmi_read->num_pre_writes * 2 * sizeof(uint32_t)) +\n"
                "\t\t(dmi_read->dmi_data_read.num_values * 2 *\n"
                "\t\tsizeof(uint32_t))))) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Insufficient space in out buffer num_read_val: [%d] num_write_val: [%d] cmd_buf_end: %pK dump_out_buf: %pK\",\n"
                "\t\t\tdmi_read->dmi_data_read.num_values,\n"
                "\t\t\tdmi_read->num_pre_writes, cmd_buf_end,\n"
                "\t\t\t(uintptr_t)dump_out_buf);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\twrite_idx = dump_out_buf->bytes_written / sizeof(uint32_t);\n"
                "\tfor (i = 0; i < dmi_read->num_pre_writes; i++) {\n"
                "\t\tif (dmi_read->pre_read_config[i].offset >\n"
                "\t\t\t(uint32_t)soc_info->reg_map[base_idx].size) {\n"
                "\t\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\t\"Reg offset out of range, offset: 0x%X reg_map size: 0x%X\",\n"
                "\t\t\t\tdmi_read->pre_read_config[i].offset,\n"
                "\t\t\t\t(uint32_t)soc_info->reg_map[base_idx].size);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\n"
                "\t\tcam_soc_util_w_mb(soc_info, base_idx,\n"
                "\t\t\tdmi_read->pre_read_config[i].offset,\n"
                "\t\t\tdmi_read->pre_read_config[i].value);\n"
                "\t\tdump_out_buf->dump_data[write_idx++] =\n"
                "\t\t\tdmi_read->pre_read_config[i].offset;\n"
                "\t\tdump_out_buf->dump_data[write_idx++] =\n"
                "\t\t\tdmi_read->pre_read_config[i].value;\n"
                "\t\tdump_out_buf->bytes_written += (2 * sizeof(uint32_t));\n"
                "\t}\n"
                "\n"
                "\tif (dmi_read->dmi_data_read.offset >\n"
                "\t\t(uint32_t)soc_info->reg_map[base_idx].size) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Reg offset out of range, offset: 0x%X reg_map size: 0x%X\",\n"
                "\t\t\tdmi_read->dmi_data_read.offset,\n"
                "\t\t\t(uint32_t)soc_info->reg_map[base_idx].size);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < dmi_read->dmi_data_read.num_values; i++) {\n"
                "\t\tdump_out_buf->dump_data[write_idx++] =\n"
                "\t\t\tdmi_read->dmi_data_read.offset;\n"
                "\t\tdump_out_buf->dump_data[write_idx++] =\n"
                "\t\t\tcam_soc_util_r_mb(soc_info, base_idx,\n"
                "\t\t\tdmi_read->dmi_data_read.offset);\n"
                "\t\tdump_out_buf->bytes_written += (2 * sizeof(uint32_t));\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < dmi_read->num_post_writes; i++) {\n"
                "\t\tif (dmi_read->post_read_config[i].offset >\n"
                "\t\t\t(uint32_t)soc_info->reg_map[base_idx].size) {",
                "\tint        i = 0, rc = 0;\n"
                "\tuint32_t   write_idx = 0;\n"
                "\tsize_t     avail, hdr_bytes, data_bytes, reg_map_size;\n"
                "\n"
                "\tif (!soc_info || !dump_out_buf || !dmi_read || !cmd_buf_end ||\n"
                "\t\tbase_idx >= soc_info->num_reg_map ||\n"
                "\t\tcmd_buf_end <= (uintptr_t)dump_out_buf ||\n"
                "\t\t(dump_out_buf->bytes_written % sizeof(uint32_t))) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Invalid input args soc_info: %pK, dump_out_buffer: %pK\",\n"
                "\t\t\tsoc_info, dump_out_buf);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tif (dmi_read->num_pre_writes > CAM_REG_DUMP_DMI_CONFIG_MAX ||\n"
                "\t\tdmi_read->num_post_writes > CAM_REG_DUMP_DMI_CONFIG_MAX) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Invalid number of requested writes, pre: %d post: %d\",\n"
                "\t\t\tdmi_read->num_pre_writes, dmi_read->num_post_writes);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tif (dmi_read->num_pre_writes >\n"
                "\t\t(SIZE_MAX / (2 * sizeof(uint32_t))) ||\n"
                "\t\tdmi_read->dmi_data_read.num_values >\n"
                "\t\t(SIZE_MAX / (2 * sizeof(uint32_t))) - dmi_read->num_pre_writes) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Integer Overflow bytes_written: [%u] num_pre_writes: [%u] num_values: [%u]\",\n"
                "\t\t\tdump_out_buf->bytes_written, dmi_read->num_pre_writes,\n"
                "\t\t\tdmi_read->dmi_data_read.num_values);\n"
                "\t\trc = -EOVERFLOW;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tavail = cmd_buf_end - (uintptr_t)dump_out_buf;\n"
                "\thdr_bytes = offsetof(struct cam_reg_dump_out_buffer, dump_data);\n"
                "\tdata_bytes = ((size_t)dmi_read->num_pre_writes +\n"
                "\t\t(size_t)dmi_read->dmi_data_read.num_values) * 2 * sizeof(uint32_t);\n"
                "\tif (avail < hdr_bytes ||\n"
                "\t\t(size_t)dump_out_buf->bytes_written > avail - hdr_bytes ||\n"
                "\t\tdata_bytes > avail - hdr_bytes - (size_t)dump_out_buf->bytes_written) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Insufficient space in out buffer num_read_val: [%d] num_write_val: [%d] cmd_buf_end: %pK dump_out_buf: %pK\",\n"
                "\t\t\tdmi_read->dmi_data_read.num_values,\n"
                "\t\t\tdmi_read->num_pre_writes, cmd_buf_end,\n"
                "\t\t\t(uintptr_t)dump_out_buf);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\treg_map_size = soc_info->reg_map[base_idx].size;\n"
                "\twrite_idx = dump_out_buf->bytes_written / sizeof(uint32_t);\n"
                "\tfor (i = 0; i < dmi_read->num_pre_writes; i++) {\n"
                "\t\tif (reg_map_size < sizeof(uint32_t) ||\n"
                "\t\t\t(size_t)dmi_read->pre_read_config[i].offset >\n"
                "\t\t\treg_map_size - sizeof(uint32_t)) {\n"
                "\t\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\t\"Reg offset out of range, offset: 0x%X reg_map size: 0x%zx\",\n"
                "\t\t\t\tdmi_read->pre_read_config[i].offset,\n"
                "\t\t\t\treg_map_size);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\n"
                "\t\tcam_soc_util_w_mb(soc_info, base_idx,\n"
                "\t\t\tdmi_read->pre_read_config[i].offset,\n"
                "\t\t\tdmi_read->pre_read_config[i].value);\n"
                "\t\tdump_out_buf->dump_data[write_idx++] =\n"
                "\t\t\tdmi_read->pre_read_config[i].offset;\n"
                "\t\tdump_out_buf->dump_data[write_idx++] =\n"
                "\t\t\tdmi_read->pre_read_config[i].value;\n"
                "\t\tdump_out_buf->bytes_written += (2 * sizeof(uint32_t));\n"
                "\t}\n"
                "\n"
                "\tif (reg_map_size < sizeof(uint32_t) ||\n"
                "\t\t(size_t)dmi_read->dmi_data_read.offset >\n"
                "\t\treg_map_size - sizeof(uint32_t)) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Reg offset out of range, offset: 0x%X reg_map size: 0x%zx\",\n"
                "\t\t\tdmi_read->dmi_data_read.offset,\n"
                "\t\t\treg_map_size);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < dmi_read->dmi_data_read.num_values; i++) {\n"
                "\t\tdump_out_buf->dump_data[write_idx++] =\n"
                "\t\t\tdmi_read->dmi_data_read.offset;\n"
                "\t\tdump_out_buf->dump_data[write_idx++] =\n"
                "\t\t\tcam_soc_util_r_mb(soc_info, base_idx,\n"
                "\t\t\tdmi_read->dmi_data_read.offset);\n"
                "\t\tdump_out_buf->bytes_written += (2 * sizeof(uint32_t));\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < dmi_read->num_post_writes; i++) {\n"
                "\t\tif (reg_map_size < sizeof(uint32_t) ||\n"
                "\t\t\t(size_t)dmi_read->post_read_config[i].offset >\n"
                "\t\t\treg_map_size - sizeof(uint32_t)) {",
            ),
            (
                "\tsize_t                         remain_len;\n"
                "\tuint32_t                       min_len;\n"
                "\tuint32_t                      *waddr, *start;\n"
                "\tuintptr_t                      cpu_addr;\n"
                "\tstruct cam_hw_soc_dump_header *hdr;\n"
                "\n"
                "\tif (!soc_info || !dump_args || !dmi_read) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Invalid input args soc_info: %pK, dump_args: %pK\",\n"
                "\t\t\tsoc_info, dump_args);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (dmi_read->num_pre_writes > CAM_REG_DUMP_DMI_CONFIG_MAX ||\n"
                "\t\tdmi_read->num_post_writes > CAM_REG_DUMP_DMI_CONFIG_MAX) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Invalid number of requested writes, pre: %d post: %d\",\n"
                "\t\t\tdmi_read->num_pre_writes, dmi_read->num_post_writes);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trc = cam_mem_get_cpu_buf(dump_args->buf_handle, &cpu_addr, &buf_len);\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_UTIL, \"Invalid handle %u rc %d\",\n"
                "\t\t\tdump_args->buf_handle, rc);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (buf_len <= dump_args->offset) {\n"
                "\t\tCAM_WARN(CAM_UTIL, \"Dump offset overshoot offset %zu len %zu\",\n"
                "\t\t\tdump_args->offset, buf_len);\n"
                "\t\trc = -ENOSPC;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\tremain_len = buf_len - dump_args->offset;\n"
                "\tmin_len = (dmi_read->num_pre_writes * 2 * sizeof(uint32_t)) +\n"
                "\t\t(dmi_read->dmi_data_read.num_values * 2 * sizeof(uint32_t)) +\n"
                "\t\tsizeof(uint32_t);\n"
                "\tif (remain_len < min_len) {\n"
                "\t\tCAM_WARN(CAM_UTIL,\n"
                "\t\t\t\"Dump Buffer exhaust read %d write %d remain %zu min %u\",\n"
                "\t\t\tdmi_read->dmi_data_read.num_values,\n"
                "\t\t\tdmi_read->num_pre_writes, remain_len,\n"
                "\t\t\tmin_len);\n"
                "\t\trc = -ENOSPC;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tdst = (uint8_t *)cpu_addr + dump_args->offset;\n"
                "\thdr = (struct cam_hw_soc_dump_header *)dst;\n"
                "\tmemset(hdr, 0, sizeof(struct cam_hw_soc_dump_header));\n"
                "\tscnprintf(hdr->tag, CAM_SOC_HW_DUMP_TAG_MAX_LEN,\n"
                "\t\t\"DMI_DUMP:\");\n"
                "\twaddr = (uint32_t *)(dst + sizeof(struct cam_hw_soc_dump_header));\n"
                "\tstart = waddr;\n"
                "\thdr->word_size = sizeof(uint32_t);\n"
                "\t*waddr = soc_info->index;\n"
                "\twaddr++;\n"
                "\tfor (i = 0; i < dmi_read->num_pre_writes; i++) {\n"
                "\t\tif (dmi_read->pre_read_config[i].offset >\n"
                "\t\t\t(uint32_t)soc_info->reg_map[base_idx].size) {\n"
                "\t\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\t\"Reg offset out of range, offset: 0x%X reg_map size: 0x%X\",\n"
                "\t\t\t\tdmi_read->pre_read_config[i].offset,\n"
                "\t\t\t\t(uint32_t)soc_info->reg_map[base_idx].size);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\n"
                "\t\tcam_soc_util_w_mb(soc_info, base_idx,\n"
                "\t\t\tdmi_read->pre_read_config[i].offset,\n"
                "\t\t\tdmi_read->pre_read_config[i].value);\n"
                "\t\t*waddr++ = dmi_read->pre_read_config[i].offset;\n"
                "\t\t*waddr++ = dmi_read->pre_read_config[i].value;\n"
                "\t}\n"
                "\n"
                "\tif (dmi_read->dmi_data_read.offset >\n"
                "\t\t(uint32_t)soc_info->reg_map[base_idx].size) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Reg offset out of range, offset: 0x%X reg_map size: 0x%X\",\n"
                "\t\t\tdmi_read->dmi_data_read.offset,\n"
                "\t\t\t(uint32_t)soc_info->reg_map[base_idx].size);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < dmi_read->dmi_data_read.num_values; i++) {\n"
                "\t\t*waddr++ = dmi_read->dmi_data_read.offset;\n"
                "\t\t*waddr++ = cam_soc_util_r_mb(soc_info, base_idx,\n"
                "\t\t\tdmi_read->dmi_data_read.offset);\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < dmi_read->num_post_writes; i++) {\n"
                "\t\tif (dmi_read->post_read_config[i].offset >\n"
                "\t\t\t(uint32_t)soc_info->reg_map[base_idx].size) {",
                "\tsize_t                         remain_len, min_len, fixed_len, reg_map_size;\n"
                "\tuint32_t                      *waddr, *start;\n"
                "\tuintptr_t                      cpu_addr;\n"
                "\tstruct cam_hw_soc_dump_header *hdr;\n"
                "\n"
                "\tif (!soc_info || !dump_args || !dmi_read ||\n"
                "\t\tbase_idx >= soc_info->num_reg_map) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Invalid input args soc_info: %pK, dump_args: %pK\",\n"
                "\t\t\tsoc_info, dump_args);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (dmi_read->num_pre_writes > CAM_REG_DUMP_DMI_CONFIG_MAX ||\n"
                "\t\tdmi_read->num_post_writes > CAM_REG_DUMP_DMI_CONFIG_MAX) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Invalid number of requested writes, pre: %d post: %d\",\n"
                "\t\t\tdmi_read->num_pre_writes, dmi_read->num_post_writes);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tfixed_len = sizeof(struct cam_hw_soc_dump_header) + sizeof(uint32_t);\n"
                "\tif (dmi_read->num_pre_writes >\n"
                "\t\t((SIZE_MAX - fixed_len) / (2 * sizeof(uint32_t))) ||\n"
                "\t\tdmi_read->dmi_data_read.num_values >\n"
                "\t\t((SIZE_MAX - fixed_len) / (2 * sizeof(uint32_t))) -\n"
                "\t\tdmi_read->num_pre_writes)\n"
                "\t\treturn -EOVERFLOW;\n"
                "\n"
                "\trc = cam_mem_get_cpu_buf(dump_args->buf_handle, &cpu_addr, &buf_len);\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_UTIL, \"Invalid handle %u rc %d\",\n"
                "\t\t\tdump_args->buf_handle, rc);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (buf_len <= dump_args->offset) {\n"
                "\t\tCAM_WARN(CAM_UTIL, \"Dump offset overshoot offset %zu len %zu\",\n"
                "\t\t\tdump_args->offset, buf_len);\n"
                "\t\trc = -ENOSPC;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\tremain_len = buf_len - dump_args->offset;\n"
                "\tmin_len = fixed_len +\n"
                "\t\t((size_t)dmi_read->num_pre_writes * 2 * sizeof(uint32_t)) +\n"
                "\t\t((size_t)dmi_read->dmi_data_read.num_values * 2 * sizeof(uint32_t));\n"
                "\tif (remain_len < min_len) {\n"
                "\t\tCAM_WARN(CAM_UTIL,\n"
                "\t\t\t\"Dump Buffer exhaust read %d write %d remain %zu min %zu\",\n"
                "\t\t\tdmi_read->dmi_data_read.num_values,\n"
                "\t\t\tdmi_read->num_pre_writes, remain_len,\n"
                "\t\t\tmin_len);\n"
                "\t\trc = -ENOSPC;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\treg_map_size = soc_info->reg_map[base_idx].size;\n"
                "\tdst = (uint8_t *)cpu_addr + dump_args->offset;\n"
                "\thdr = (struct cam_hw_soc_dump_header *)dst;\n"
                "\tmemset(hdr, 0, sizeof(struct cam_hw_soc_dump_header));\n"
                "\tscnprintf(hdr->tag, CAM_SOC_HW_DUMP_TAG_MAX_LEN,\n"
                "\t\t\"DMI_DUMP:\");\n"
                "\twaddr = (uint32_t *)(dst + sizeof(struct cam_hw_soc_dump_header));\n"
                "\tstart = waddr;\n"
                "\thdr->word_size = sizeof(uint32_t);\n"
                "\t*waddr = soc_info->index;\n"
                "\twaddr++;\n"
                "\tfor (i = 0; i < dmi_read->num_pre_writes; i++) {\n"
                "\t\tif (reg_map_size < sizeof(uint32_t) ||\n"
                "\t\t\t(size_t)dmi_read->pre_read_config[i].offset >\n"
                "\t\t\treg_map_size - sizeof(uint32_t)) {\n"
                "\t\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\t\"Reg offset out of range, offset: 0x%X reg_map size: 0x%zx\",\n"
                "\t\t\t\tdmi_read->pre_read_config[i].offset,\n"
                "\t\t\t\treg_map_size);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\n"
                "\t\tcam_soc_util_w_mb(soc_info, base_idx,\n"
                "\t\t\tdmi_read->pre_read_config[i].offset,\n"
                "\t\t\tdmi_read->pre_read_config[i].value);\n"
                "\t\t*waddr++ = dmi_read->pre_read_config[i].offset;\n"
                "\t\t*waddr++ = dmi_read->pre_read_config[i].value;\n"
                "\t}\n"
                "\n"
                "\tif (reg_map_size < sizeof(uint32_t) ||\n"
                "\t\t(size_t)dmi_read->dmi_data_read.offset >\n"
                "\t\treg_map_size - sizeof(uint32_t)) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Reg offset out of range, offset: 0x%X reg_map size: 0x%zx\",\n"
                "\t\t\tdmi_read->dmi_data_read.offset,\n"
                "\t\t\treg_map_size);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < dmi_read->dmi_data_read.num_values; i++) {\n"
                "\t\t*waddr++ = dmi_read->dmi_data_read.offset;\n"
                "\t\t*waddr++ = cam_soc_util_r_mb(soc_info, base_idx,\n"
                "\t\t\tdmi_read->dmi_data_read.offset);\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < dmi_read->num_post_writes; i++) {\n"
                "\t\tif (reg_map_size < sizeof(uint32_t) ||\n"
                "\t\t\t(size_t)dmi_read->post_read_config[i].offset >\n"
                "\t\t\treg_map_size - sizeof(uint32_t)) {",
            ),
            (
                "\tsize_t                         remain_len;\n"
                "\tuint32_t                       min_len;\n"
                "\tuint32_t                      *waddr, *start;\n"
                "\tuintptr_t                      cpu_addr;\n"
                "\tstruct cam_hw_soc_dump_header  *hdr;\n"
                "\n"
                "\tif (!soc_info || !dump_args || !reg_read) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Invalid input args soc_info: %pK, dump_out_buffer: %pK reg_read: %pK\",\n"
                "\t\t\tsoc_info, dump_args, reg_read);\n"
                "\t\trc = -EINVAL;\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\trc = cam_mem_get_cpu_buf(dump_args->buf_handle, &cpu_addr, &buf_len);\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_UTIL, \"Invalid handle %u rc %d\",\n"
                "\t\t\tdump_args->buf_handle, rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\tif (buf_len <= dump_args->offset) {\n"
                "\t\tCAM_WARN(CAM_UTIL, \"Dump offset overshoot %zu %zu\",\n"
                "\t\t\tdump_args->offset, buf_len);\n"
                "\t\trc = -ENOSPC;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\tremain_len = buf_len - dump_args->offset;\n"
                "\tmin_len = (reg_read->num_values * 2 * sizeof(uint32_t)) +\n"
                "\t\tsizeof(struct cam_hw_soc_dump_header) + sizeof(uint32_t);\n"
                "\tif (remain_len < min_len) {\n"
                "\t\tCAM_WARN(CAM_UTIL,\n"
                "\t\t\t\"Dump Buffer exhaust read_values %d remain %zu min %u\",\n"
                "\t\t\treg_read->num_values,\n"
                "\t\t\tremain_len,\n"
                "\t\t\tmin_len);\n"
                "\t\trc = -ENOSPC;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\tdst = (uint8_t *)cpu_addr + dump_args->offset;\n"
                "\thdr = (struct cam_hw_soc_dump_header *)dst;\n"
                "\tmemset(hdr, 0, sizeof(struct cam_hw_soc_dump_header));\n"
                "\tscnprintf(hdr->tag, CAM_SOC_HW_DUMP_TAG_MAX_LEN, \"%s_REG:\",\n"
                "\t\tsoc_info->dev_name);\n"
                "\twaddr = (uint32_t *)(dst + sizeof(struct cam_hw_soc_dump_header));\n"
                "\tstart = waddr;\n"
                "\thdr->word_size = sizeof(uint32_t);\n"
                "\t*waddr = soc_info->index;\n"
                "\twaddr++;\n"
                "\tfor (i = 0; i < reg_read->num_values; i++) {\n"
                "\t\tif ((reg_read->offset + (i * sizeof(uint32_t))) >\n"
                "\t\t\t(uint32_t)soc_info->reg_map[base_idx].size) {\n"
                "\t\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\t\"Reg offset out of range, offset: 0x%X reg_map size: 0x%X\",\n"
                "\t\t\t\t(reg_read->offset + (i * sizeof(uint32_t))),\n"
                "\t\t\t\t(uint32_t)soc_info->reg_map[base_idx].size);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}",
                "\tsize_t                         remain_len, min_len, fixed_len, reg_map_size, reg_offset;\n"
                "\tuint32_t                      *waddr, *start;\n"
                "\tuintptr_t                      cpu_addr;\n"
                "\tstruct cam_hw_soc_dump_header  *hdr;\n"
                "\n"
                "\tif (!soc_info || !dump_args || !reg_read ||\n"
                "\t\tbase_idx >= soc_info->num_reg_map) {\n"
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Invalid input args soc_info: %pK, dump_out_buffer: %pK reg_read: %pK\",\n"
                "\t\t\tsoc_info, dump_args, reg_read);\n"
                "\t\trc = -EINVAL;\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\tfixed_len = sizeof(struct cam_hw_soc_dump_header) + sizeof(uint32_t);\n"
                "\tif (reg_read->num_values >\n"
                "\t\t((SIZE_MAX - fixed_len) / (2 * sizeof(uint32_t))))\n"
                "\t\treturn -EOVERFLOW;\n"
                "\trc = cam_mem_get_cpu_buf(dump_args->buf_handle, &cpu_addr, &buf_len);\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_UTIL, \"Invalid handle %u rc %d\",\n"
                "\t\t\tdump_args->buf_handle, rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\tif (buf_len <= dump_args->offset) {\n"
                "\t\tCAM_WARN(CAM_UTIL, \"Dump offset overshoot %zu %zu\",\n"
                "\t\t\tdump_args->offset, buf_len);\n"
                "\t\trc = -ENOSPC;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\tremain_len = buf_len - dump_args->offset;\n"
                "\tmin_len = fixed_len +\n"
                "\t\t((size_t)reg_read->num_values * 2 * sizeof(uint32_t));\n"
                "\tif (remain_len < min_len) {\n"
                "\t\tCAM_WARN(CAM_UTIL,\n"
                "\t\t\t\"Dump Buffer exhaust read_values %d remain %zu min %zu\",\n"
                "\t\t\treg_read->num_values,\n"
                "\t\t\tremain_len,\n"
                "\t\t\tmin_len);\n"
                "\t\trc = -ENOSPC;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\treg_map_size = soc_info->reg_map[base_idx].size;\n"
                "\tdst = (uint8_t *)cpu_addr + dump_args->offset;\n"
                "\thdr = (struct cam_hw_soc_dump_header *)dst;\n"
                "\tmemset(hdr, 0, sizeof(struct cam_hw_soc_dump_header));\n"
                "\tscnprintf(hdr->tag, CAM_SOC_HW_DUMP_TAG_MAX_LEN, \"%s_REG:\",\n"
                "\t\tsoc_info->dev_name);\n"
                "\twaddr = (uint32_t *)(dst + sizeof(struct cam_hw_soc_dump_header));\n"
                "\tstart = waddr;\n"
                "\thdr->word_size = sizeof(uint32_t);\n"
                "\t*waddr = soc_info->index;\n"
                "\twaddr++;\n"
                "\tfor (i = 0; i < reg_read->num_values; i++) {\n"
                "\t\treg_offset = (size_t)reg_read->offset +\n"
                "\t\t\t((size_t)i * sizeof(uint32_t));\n"
                "\t\tif (reg_map_size < sizeof(uint32_t) ||\n"
                "\t\t\treg_offset > reg_map_size - sizeof(uint32_t)) {\n"
                "\t\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\t\"Reg offset out of range, offset: 0x%zx reg_map size: 0x%zx\",\n"
                "\t\t\t\treg_offset, reg_map_size);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}",
            ),
            (
                "\tif (rc || !cpu_addr || (buf_size == 0)) {\n"
                "\t\tCAM_ERR(CAM_UTIL, \"Failed in Get cpu addr, rc=%d, cpu_addr=%pK\",\n"
                "\t\t\trc, (void *)cpu_addr);\n"
                "\t\tif (rc)\n"
                "\t\t\treturn rc;\n"
                "\t\tgoto end;\n"
                "\t}",
                "\tif (rc || !cpu_addr || (buf_size == 0)) {\n"
                "\t\tCAM_ERR(CAM_UTIL, \"Failed in Get cpu addr, rc=%d, cpu_addr=%pK\",\n"
                "\t\t\trc, (void *)cpu_addr);\n"
                "\t\tif (rc)\n"
                "\t\t\treturn rc;\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}",
            ),
            (
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Invalid params for cmd buf len: %zu size: %zu remain_len: %zu\",\n"
                "\t\t\t(size_t)cmd_desc->length, (size_t)cmd_desc->length,\n"
                "\t\t\tremain_len);",
                "\t\tCAM_ERR(CAM_UTIL,\n"
                "\t\t\t\"Invalid params for cmd buf len: %zu size: %zu remain_len: %zu\",\n"
                "\t\t\t(size_t)cmd_desc->length, (size_t)cmd_desc->size,\n"
                "\t\t\tremain_len);",
            ),
            (
                "\treg_input_info = (struct cam_reg_dump_input_info *) cmd_buf_start;\n"
                "\tif ((reg_input_info->num_dump_sets > 1) && (sizeof(uint32_t) >",
                "\tif ((cmd_in_data_end - cmd_buf_start) <\n"
                "\t\tsizeof(struct cam_reg_dump_input_info)) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\treg_input_info = (struct cam_reg_dump_input_info *) cmd_buf_start;\n"
                "\tif ((reg_input_info->num_dump_sets > 1) && (sizeof(uint32_t) >",
            ),
            (
                "\t\tif ((cmd_in_data_end - cmd_buf_start) <= (uintptr_t)\n"
                "\t\t\treg_input_info->dump_set_offsets[i]) {",
                "\t\tif (((cmd_in_data_end - cmd_buf_start) <= (uintptr_t)\n"
                "\t\t\treg_input_info->dump_set_offsets[i]) ||\n"
                "\t\t\t(((cmd_in_data_end - cmd_buf_start) -\n"
                "\t\t\t(uintptr_t)reg_input_info->dump_set_offsets[i]) <\n"
                "\t\t\tsizeof(struct cam_reg_dump_desc))) {",
            ),
            (
                "\t\tif ((cmd_buf_end - cmd_buf_start) <= (uintptr_t)\n"
                "\t\t\t(reg_dump_desc->dump_buffer_offset +\n"
                "\t\t\tsizeof(struct cam_reg_dump_out_buffer))) {",
                "\t\tif (((size_t)reg_dump_desc->dump_buffer_offset >=\n"
                "\t\t\t(cmd_buf_end - cmd_buf_start)) ||\n"
                "\t\t\t(((cmd_buf_end - cmd_buf_start) -\n"
                "\t\t\t(size_t)reg_dump_desc->dump_buffer_offset) <=\n"
                "\t\t\tsizeof(struct cam_reg_dump_out_buffer))) {",
            ),
            (
                "\t\tif (reg_base_idx > soc_info->num_reg_map) {",
                "\t\tif (reg_base_idx >= soc_info->num_reg_map) {",
            ),
            (
                "\t\tif (user_triggered_dump) {\n"
                "\t\t\trc = cam_soc_util_user_reg_dump(reg_dump_desc,",
                "\t\tif (user_triggered_dump) {\n"
                "\t\t\tif (!soc_dump_args) {\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\tgoto end;\n"
                "\t\t\t}\n"
                "\t\t\trc = cam_soc_util_user_reg_dump(reg_dump_desc,",
            ),
        ],
    )
