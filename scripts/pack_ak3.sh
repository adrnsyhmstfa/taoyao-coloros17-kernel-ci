#!/usr/bin/env bash
set -euo pipefail

# Pack a ColorOS 17-safe Boot-Only AnyKernel3 ZIP (NEVER overwrites vendor_boot or dtbo!)
IMAGE_PATH="${1:?Usage: $0 <Image> <out_zip> <kernel_string> [full_mode:true|false] [dtb_path] [dtbo_path]}"
OUT_ZIP="${2:?Missing out_zip}"
KERNEL_STR="${3:-Arunika-COS17 (KSU-Next + SuSFS v2.4.0 + NoMount + fgetpriority)}"
FULL_MODE="${4:-false}"
DTB_PATH="${5:-}"
DTBO_PATH="${6:-}"

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

git clone --depth=1 https://github.com/osm0sis/AnyKernel3.git "$WORK/ak3"
rm -rf "$WORK/ak3/.git" "$WORK/ak3/README.md" "$WORK/ak3/modules" "$WORK/ak3/patch" "$WORK/ak3/ramdisk"

cp "$IMAGE_PATH" "$WORK/ak3/Image"

if [[ "$FULL_MODE" == "true" ]]; then
  [[ -n "$DTB_PATH" && -f "$DTB_PATH" ]] && cp "$DTB_PATH" "$WORK/ak3/dtb"
  [[ -n "$DTBO_PATH" && -f "$DTBO_PATH" ]] && cp "$DTBO_PATH" "$WORK/ak3/dtbo.img"
  FLASH_EXTRA='
[ -f dtbo.img ] && flash_dtbo;
'
  MODE_DESC="Full AOSP/Lineage mode (boot + dtbo)"
else
  FLASH_EXTRA=""
  MODE_DESC="ColorOS 17 Safe Boot-Only mode (preserves vendor_boot & dtbo)"
fi

cat > "$WORK/ak3/anykernel.sh" <<EOF
### AnyKernel3 Ramdisk Mod Script
## Xiaomi 12 Lite (taoyao) — ${MODE_DESC}

properties() { '
kernel.string=${KERNEL_STR}
do.devicecheck=0
do.modules=0
do.systemless=0
do.cleanup=1
do.cleanuponabort=0
'; }

BLOCK=boot;
IS_SLOT_DEVICE=auto;
SLOT_SELECT=active;
NO_BLOCK_DISPLAY=1;
RAMDISK_COMPRESSION=auto;

. tools/ak3-core.sh;

ui_print "--------------------------------------------------";
ui_print " ${KERNEL_STR}";
ui_print " Mode: ${MODE_DESC}";
ui_print "--------------------------------------------------";

split_boot;
flash_boot;
${FLASH_EXTRA}
ui_print "Done!";
EOF

mkdir -p "$(dirname "$OUT_ZIP")"
(cd "$WORK/ak3" && zip -r9 "$OUT_ZIP" . -x '*.git*')
echo "[OK] Packed AnyKernel3 ZIP: $OUT_ZIP ($(stat -c%s "$OUT_ZIP") bytes)"
