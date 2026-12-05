#!/bin/bash
# Assemble the complete distribution: NullMoth's complete package is the base (it carries the
# audio, SMN, HDA and GPU kexts, the Vulkan loader, the DLSS/boost tools, the AIR resources and
# the video codec libraries), and this fork's built driver components replace the files it
# optimizes. A package built any other way is the "experimental" subset that was published as
# 完整包 before 2026-12-06 and lacks most of those components.
#
# Usage: package_complete.sh <upstream-pkgroot> <fork-full-pkgroot> <output.tar.gz>
#   upstream-pkgroot    the extracted pkgroot/ of NullMoth's complete release (v3.1)
#   fork-full-pkgroot   the extracted pkgroot/ of this fork's smoother-edition-full package;
#                       its NVRM/NVRMFB/NVRMAGDC, NVAccel, Metal plugin, translator, codec,
#                       NVK, LLVM runtime and AIR probe replace the upstream ones.
set -euo pipefail
base=${1:?upstream complete pkgroot}
ours=${2:?fork full pkgroot}
out=${3:?output .tar.gz}
case "$out" in *.tar.gz) ;; *) echo "output must end in .tar.gz" >&2; exit 2;; esac
repo=$(cd "$(dirname "$0")/.." && pwd)
for d in "$base/Library" "$ours/Library"; do
  [ -d "$d" ] || { echo "not a package root: ${d%/Library}" >&2; exit 2; }
done
for f in Library/Extensions/NVRM.kext Library/Extensions/NVRMFB.kext Library/Extensions/NVRMAGDC.kext \
         Library/GPUBundles/NVMTLDriver.bundle/Contents/MacOS/NVMTLDriver \
         Library/GPUBundles/NVMTLDriver.bundle/Contents/MacOS/libnvmtl_translate.dylib \
         Library/GPUBundles/NVMTLDriver.bundle/Contents/MacOS/libnvencvt.dylib \
         Library/GPUBundles/NVMTLDriver.bundle/Contents/MacOS/nvmtl-air-dis \
         Library/GPUBundles/NVMTLDriver.bundle/Contents/MacOS/air-runtime/libLLVM.dylib \
         Library/GPUBundles/nvmtl/libvulkan_nouveau.dylib air-runtime-probe.bc; do
  [ -e "$ours/$f" ] || { echo "the fork package lacks $f" >&2; exit 2; }
done

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
root=$tmp/pkgroot
cp -R "$base/." "$root/"
rm -rf "$root/Users" "$root/BASELINE-IDENTITY.json"

gpu=$root/Library/GPUBundles
ext=$root/Library/Extensions
variants=$root/Library/NullMoth/kexts
bundle=$gpu/NVMTLDriver.bundle
macos=$bundle/Contents/MacOS
[ -d "$bundle/Contents/Resources" ] || { echo "the base package lacks the Metal plugin's Resources" >&2; exit 2; }
[ -f "$macos/air-runtime/libzstd.1.dylib" ] || { echo "the base package lacks the Metal plugin's libzstd" >&2; exit 2; }

# Kernel extensions this fork builds. The audio kext, the SMN/HDA/GPU kexts and the Ryzen
# helper in the base package are carried unchanged for the app and the complete installer.
for k in NVRM NVRMFB NVRMAGDC; do
  rm -rf "$ext/$k.kext"
  cp -R "$ours/Library/Extensions/$k.kext" "$ext/$k.kext"
done
rm -rf "$ext/NVAccel.kext"
cp -R "$ours/Library/NullMoth/kexts/15/NVAccel.kext" "$ext/NVAccel.kext"
for t in 15 26; do
  rm -rf "$variants/$t"
  mkdir -p "$variants/$t"
  cp -R "$ours/Library/NullMoth/kexts/$t/NVAccel.kext" "$variants/$t/NVAccel.kext"
done

# Metal plugin: keep upstream's Resources (sass caches, licence texts), libzstd and the ten
# video codec libraries; replace the code this fork builds.
rm -rf "$bundle/Contents/_CodeSignature"
cp "$repo/package/full/Info.plist" "$bundle/Contents/Info.plist"
cp "$ours/Library/GPUBundles/NVMTLDriver.bundle/Contents/MacOS/NVMTLDriver" "$macos/NVMTLDriver"
cp "$ours/Library/GPUBundles/NVMTLDriver.bundle/Contents/MacOS/libnvmtl_translate.dylib" "$macos/libnvmtl_translate.dylib"
cp "$ours/Library/GPUBundles/NVMTLDriver.bundle/Contents/MacOS/libnvencvt.dylib" "$macos/libnvencvt.dylib"
cp "$ours/Library/GPUBundles/NVMTLDriver.bundle/Contents/MacOS/nvmtl-air-dis" "$macos/nvmtl-air-dis"
cp "$ours/Library/GPUBundles/NVMTLDriver.bundle/Contents/MacOS/air-runtime/libLLVM.dylib" "$macos/air-runtime/libLLVM.dylib"

# NVK: keep upstream's Vulkan loader (it is what applications load) and replace the ICD.
cp "$ours/Library/GPUBundles/nvmtl/libvulkan_nouveau.dylib" "$gpu/nvmtl/libvulkan_nouveau.dylib"
cp "$repo/package/full/nvk_icd.json" "$gpu/nvmtl/nvk_icd.json"
cp "$repo/package/full/nvrm610.conf" "$gpu/nvmtl/nvrm610.conf"
cp "$repo/package/full/nvmtl-allow.txt" "$gpu/nvmtl-allow.txt"

for script in install.sh uninstall.sh fw_fetch.sh sums_complete.sh nullmoth-runtime-check.sh \
              safari_gpu_copy.sh boost_daemon.sh dlss_fetch.sh; do
  install -m 755 "$repo/package/$script" "$root/$script"
done
cp "$ours/air-runtime-probe.bc" "$root/air-runtime-probe.bc"
cp "$repo/LICENSE" "$repo/NOTICE" "$root/"
cp "$repo/docs/FULL-INSTALL.md" "$root/安装说明.md"
# Merge licences: this fork's set wins, the base keeps the texts it alone carries.
cp -R "$repo/licenses/." "$root/licenses/"

codesign -f -s - --deep "$bundle"
codesign --verify --deep --strict "$bundle"
codesign --verify --strict "$gpu/nvmtl/libvulkan_nouveau.dylib"
bash "$root/nullmoth-runtime-check.sh" "$root" "$(sw_vers -productVersion)" >/dev/null
(cd "$root" && find . -type f ! -name SHA256SUMS -print0 | xargs -0 shasum -a 256 > SHA256SUMS)
(cd "$root" && shasum -a 256 --strict -c SHA256SUMS --quiet)
bash "$root/sums_complete.sh" "$root"
bash "$repo/package/check_package.sh" "$root"
COPYFILE_DISABLE=1 tar -czf "$tmp/out.tar.gz" -C "$tmp" pkgroot
mv "$tmp/out.tar.gz" "$out"
echo "wrote $out ($(find "$root" -type f | wc -l | tr -d ' ') files)"
