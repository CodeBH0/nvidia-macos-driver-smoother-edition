#!/bin/bash
# Run against the installer's private, checksum-verified payload.
set -uo pipefail
export PATH=/usr/bin:/bin:/usr/sbin:/sbin
root=${1:?package root}
os_version=${2:-}
bundle=$root/Library/GPUBundles/NVMTLDriver.bundle
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

# The complete package carries upstream's Mach-O load-command checker. Walk the
# userland payload with it so a binary built for a newer macOS is refused before
# anything is installed. Status 3 means "not a Mach-O", which is fine for a
# resource but not for a dylib or a bundle executable.
if [ -n "$os_version" ] && [ -x "$root/nullmoth-runtime-check" ] && [ -d "$root/Library/GPUBundles" ]; then
  count=0
  while IFS= read -r -d '' binary; do
    output=$("$root/nullmoth-runtime-check" "$os_version" "$binary" 2>&1); status=$?
    case "$status" in
      0) printf '%s\n' "$output"; count=$((count+1));;
      3) case "$binary" in *.dylib) echo "STOP a runtime binary has no readable Mach-O load commands: $binary"; exit 1;; esac
         case "${binary%/*}" in */Contents/MacOS) echo "STOP a bundle executable has no readable Mach-O load commands: $binary"; exit 1;; esac;;
      *) printf '%s\n' "$output"; exit 1;;
    esac
  done < <(find "$root/Library/GPUBundles" -type f -print0)
  [ "$count" -gt 0 ] || { echo "STOP no runnable x86_64 userland payload was identified"; exit 1; }
fi

codesign --verify --deep --strict "$bundle" || { echo "STOP the Metal driver bundle's seal does not verify"; exit 1; }
codesign --verify --strict "$root/Library/GPUBundles/nvmtl/libvulkan_nouveau.dylib" || { echo "STOP the NVK library's seal does not verify"; exit 1; }
"$bundle/Contents/MacOS/nvmtl-air-dis" -S "$root/air-runtime-probe.bc" -o "$tmp/probe.ll" || { echo "STOP the packaged LLVM could not decode the bitcode probe"; exit 1; }
grep -Fq '@smoother_air_probe()' "$tmp/probe.ll" || { echo "STOP the bitcode probe did not decode as expected"; exit 1; }
echo 'Packaged LLVM loaded and decoded the bitcode probe'
