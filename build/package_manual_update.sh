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
  echo "用法: $0 [--full <LLVM prefix> <LLVM license>] <release-inputs> <NVMTLDriver> <libnvmtl_translate.dylib> <libnvencvt.dylib> <输出.tar.gz>" >&2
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
  full_root=$tmp/pkgroot
  gpu=$full_root/Library/GPUBundles
  ext=$full_root/Library/Extensions
  variants=$full_root/Library/NullMoth/kexts
  bundle=$gpu/NVMTLDriver.bundle
  macos=$bundle/Contents/MacOS
  mkdir -p "$ext" "$variants" "$bundle/Contents"
  mv "$extensions/common/"*.kext "$ext/"
  mv "$extensions/15" "$extensions/26" "$variants/"
  mv "$metal" "$macos"
  mv "$nvk" "$gpu/nvmtl"

  cp "$repo/package/full/Info.plist" "$bundle/Contents/"
  cp "$repo/package/full/nvmtl-allow.txt" "$gpu/"
  cp "$repo/package/full/"{nvk_icd.json,nvrm610.conf} "$gpu/nvmtl/"
  mkdir "$macos/air-runtime"
  stage_binary "$llvm/lib/libLLVM.dylib" "$macos/air-runtime/libLLVM.dylib"
  # The release runtime is linked only against macOS system libraries.
  otool -L "$macos/air-runtime/libLLVM.dylib" |
    awk 'NR > 2 && $1 !~ /^\/(usr\/lib|System\/Library)\// { bad=1 } END { exit bad }' ||
    { echo "LLVM 运行库含未打包依赖" >&2; exit 1; }
  bash "$repo/build/build_air_dis.sh" "$macos"
  for binary in "$macos/"* "$macos/air-runtime/libLLVM.dylib" "$gpu/nvmtl/libvulkan_nouveau.dylib"; do
    [ -f "$binary" ] || continue
    vtool -show-build "$binary" | awk '
      $1 == "minos" || $1 == "version" {
        split($2, version, ".");
        if (version[1] < 15 || (version[1] == 15 && version[2] + 0 == 0 && version[3] + 0 == 0)) compatible=1
      }
      END { exit !compatible }' || { echo "产物要求高于 macOS 15.0 或缺少部署版本 $binary" >&2; exit 1; }
  done
  codesign -f -s - "$bundle"
  codesign --verify --deep --strict "$bundle"

  test -s "$llvm_license"
  cp "$llvm_license" "$root/licenses/LLVM-LICENSE.txt"
  mv "$root/"{LICENSE,NOTICE,licenses} "$full_root/"
  cp "$repo/docs/FULL-INSTALL.md" "$full_root/安装说明.md"
  for script in install.sh uninstall.sh fw_fetch.sh sums_complete.sh nullmoth-runtime-check.sh; do
    install -m 755 "$repo/package/$script" "$full_root/$script"
  done
  printf 'define i32 @smoother_air_probe() { ret i32 0 }\n' |
    "$llvm/bin/llvm-as" -o "$full_root/air-runtime-probe.bc"
  "$full_root/nullmoth-runtime-check.sh" "$full_root"
  (
    cd "$full_root"
    find . -type f ! -name SHA256SUMS -print0 | xargs -0 shasum -a 256 > SHA256SUMS
    shasum -a 256 --strict -c SHA256SUMS --quiet
  )
  bash "$full_root/sums_complete.sh" "$full_root"
  archive_root=pkgroot
else
  archive_root=smoother-edition
fi
COPYFILE_DISABLE=1 tar -czf "$tmp/update.tar.gz" -C "$tmp" "$archive_root"
mv "$tmp/update.tar.gz" "$out"
