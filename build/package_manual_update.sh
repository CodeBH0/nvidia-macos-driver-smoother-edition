#!/bin/bash
# Build either tar.gz distribution from the same locally built driver components.
set -euo pipefail
full=0
if [ "${1:-}" = --full ]; then
  full=1
  llvm=${2:?LLVM install prefix}
  llvm_license=${3:?llvm-project/llvm/LICENSE.TXT}
  shift 3
fi
[ "$#" -eq 5 ] || {
  echo "用法: $0 <release-inputs> <NVMTLDriver> <libnvmtl_translate.dylib> <libnvencvt.dylib> <输出.tar.gz>" >&2
  echo "完整包请用 build/package_complete.sh <上游完整包 pkgroot> <本 fork 组件树> <输出.tar.gz>" >&2
  exit 2
}
inputs=$1
plugin=$2
translator=$3
codec=$4
out=$5
case "$out" in *.tar.gz) ;; *) echo "输出文件必须以 .tar.gz 结尾" >&2; exit 2;; esac

repo=$(cd "$(dirname "$0")/.." && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
root=$tmp/smoother-edition
extensions=$root/kexts
metal=$root/NVMTLDriver
nvk=$root/nvk
mkdir -p "$extensions/common" "$extensions/15" "$extensions/26" "$metal" "$nvk"

check_binary() {
  if [ ! -f "$1" ] || [ "$(lipo -archs "$1")" != x86_64 ]; then
    echo "缺少 x86_64 Mach-O 文件 $1" >&2
    exit 1
  fi
  if strings -a "$1" | LC_ALL=C grep -E '/Users/[^/[:space:]]+/|/Volumes/[^/[:space:]]+/|/(private/)?tmp/smoother-edition\.' >/dev/null; then
    echo "产物包含本机构建路径 $1" >&2
    exit 1
  fi
}

stage_kext() {
  local source=$1 dest=$2 name
  name=$(basename "$source" .kext)
  check_binary "$source/Contents/MacOS/$name"
  plutil -lint "$source/Contents/Info.plist" >/dev/null
  "$repo/build/check_kext_libraries.sh" "$source"
  cp -R "$source" "$dest/"
}

stage_binary() {
  cp "$1" "$2"
  case "$2" in
    *.dylib) install_name_tool -id "@rpath/${2##*/}" "$2";;
  esac
  check_binary "$2"
  codesign -f -s - "$2"
  codesign --verify --strict "$2"
}

stage_kext "$inputs/kexts/nvrm/NVRM.kext" "$extensions/common"
stage_kext "$inputs/kexts/fb/NVRMFB.kext" "$extensions/common"
stage_kext "$inputs/kexts/agdc/NVRMAGDC.kext" "$extensions/common"
stage_kext "$inputs/kexts/accel/NVAccel.kext" "$extensions/15"
stage_kext "$inputs/kexts/accel26/NVAccel.kext" "$extensions/26"
stage_binary "$plugin" "$metal/NVMTLDriver"
stage_binary "$translator" "$metal/libnvmtl_translate.dylib"
stage_binary "$codec" "$metal/libnvencvt.dylib"
stage_binary "$inputs/nvk/libvulkan_nouveau.dylib" "$nvk/libvulkan_nouveau.dylib"

cp "$repo/docs/MANUAL-INSTALL.md" "$root/安装说明.md"
cp "$repo/LICENSE" "$repo/NOTICE" "$root/"
cp -R "$repo/licenses" "$root/"
cp "$repo/translator/LICENSE" "$root/licenses/metal2vulkan-LICENSE.txt"
cp "$repo/translator/COPYING" "$root/licenses/metal2vulkan-COPYING.txt"
if [ "$full" -eq 1 ]; then
  echo "完整包已改由 build/package_complete.sh 组装：以上游完整发行包为底，叠加本仓库优化组件。" >&2
  echo "本脚本只生成增量包（不含上游完整包里的音频、SMN/HDA、Vulkan loader、DLSS 等组件）。" >&2
  exit 2
else
  archive_root=smoother-edition
fi
COPYFILE_DISABLE=1 tar -czf "$tmp/update.tar.gz" -C "$tmp" "$archive_root"
mv "$tmp/update.tar.gz" "$out"
