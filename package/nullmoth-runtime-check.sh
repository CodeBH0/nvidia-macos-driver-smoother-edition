#!/bin/bash
# Run against the installer's private, checksum-verified payload.
set -euo pipefail
export PATH=/usr/bin:/bin:/usr/sbin:/sbin
root=${1:?package root}
bundle=$root/Library/GPUBundles/NVMTLDriver.bundle
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
codesign --verify --deep --strict "$bundle"
codesign --verify --strict "$root/Library/GPUBundles/nvmtl/libvulkan_nouveau.dylib"
"$bundle/Contents/MacOS/nvmtl-air-dis" -S "$root/air-runtime-probe.bc" -o "$tmp/probe.ll"
grep -Fq '@smoother_air_probe()' "$tmp/probe.ll"
echo 'Packaged LLVM loaded and decoded the bitcode probe'
