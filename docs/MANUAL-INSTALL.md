# 增量包手动安装与恢复

> 增量包已在 RTX 4060 Laptop、macOS 26.7.1（25G241）完成安装和回退验收。全新安装可查阅 [完整包实验版](FULL-INSTALL.md)。

本包是 NullMoth v3.4.1 的手动更新包。先确认现有 v3.4.1 能正常启动并加载 Metal。更新沿用现有的 OpenCore 设置、620.70.06 固件、插件资源、配置文件及 Allow List。若系统启用了 `NMTrust`（`/Library/Extensions/NMTrustList.kext`），替换 `NVMTLDriver` / `libvulkan_nouveau.dylib` 后须同步更新 `NMTrustList.kext` 的 CDHash 列表再重建 AuxKC。

## 解压与备份

```sh
tar -xzf smoother-edition-3.4.1-r2.tar.gz
cd smoother-edition
```

在 `/Library/NullMoth/backups/` 下备份当前 NVRM、NVRMFB、NVRMAGDC、NVAccel、整个 `NVMTLDriver.bundle`、`nvmtl/libvulkan_nouveau.dylib` 和当前辅助内核集合。记下当前 macOS 主版本。已使用 `/Library/NullMoth/kexts/<主版本>/NVAccel.kext` 作为版本来源的系统，也备份对应副本。

## 替换驱动文件

| 解压后的文件 | 系统中的目标 |
|---|---|
| `kexts/common/*.kext` | `/Library/Extensions/` 中同名的三个 kext |
| `kexts/26/NVAccel.kext` 或 `kexts/15/NVAccel.kext` | `/Library/Extensions/NVAccel.kext`，按系统主版本二选一 |
| `NVMTLDriver/*` | `/Library/GPUBundles/NVMTLDriver.bundle/Contents/MacOS/` 中同名的三个文件 |
| `nvk/libvulkan_nouveau.dylib` | `/Library/GPUBundles/nvmtl/libvulkan_nouveau.dylib` |

逐个移除已备份的旧 kext，再用 `sudo ditto 源 目标` 拷入整个新 bundle。插件只替换表中的三个文件。现有部署若也在 `nvmtl/` 保存翻译器副本，更新为同一版本。安装文件归 `root:wheel` 所有，目录与可执行文件使用 `0755`，普通数据文件可由系统读取。

替换插件内的二进制后重新签名 bundle，然后使用真机验收采用的 `kmutil create` 重建 AuxKC。若系统没有 `/Library/Apple/System/Library/Extensions`，省略对应的 `-r` 参数。

```sh
sudo codesign --force --sign - /Library/GPUBundles/NVMTLDriver.bundle
codesign --verify --deep --strict /Library/GPUBundles/NVMTLDriver.bundle
sudo kmutil create -n aux --volume-root / --allow-missing-kdk \
  --kernel /System/Library/Kernels/kernel \
  -B /System/Library/KernelCollections/BootKernelExtensions.kc \
  -S /System/Library/KernelCollections/SystemKernelExtensions.kc \
  -r /Library/Extensions -r /Library/Apple/System/Library/Extensions \
  -A /Library/KernelCollections/AuxiliaryKernelExtensions.smoother.kc -z
kmutil inspect -a x86_64 -A /Library/KernelCollections/AuxiliaryKernelExtensions.smoother.kc
```

确认新集合包含 NVRM、NVRMFB、NVRMAGDC、NVAccel，以及原集合中所需的其他扩展，然后替换 AuxKC。

```sh
sudo chmod 644 /Library/KernelCollections/AuxiliaryKernelExtensions.smoother.kc
sudo mv -f /Library/KernelCollections/AuxiliaryKernelExtensions.smoother.kc /Library/KernelCollections/AuxiliaryKernelExtensions.kc
```

若系统设置提示批准内核扩展，按提示处理。确认内核集合建立成功后重启；若需要立即刷新 Dock 图标缓存，可清理 `/Library/Caches/com.apple.iconservices.store/*` 与 `"$(getconf DARWIN_USER_CACHE_DIR)/com.apple.iconservices"` 后重启 `Dock`。如需开启 10-bit 色深或实验性 HDR10，在 OpenCore `boot-args` 中加入 `nvfb10bit=1 nvfbhdr=1 nvfb30bitexp=1`。用 `kmutil showloaded --list-only` 和 `system_profiler SPDisplaysDataType` 检查。

## 恢复

若正常启动失败，在实际启动的 OpenCore 配置中临时加入 `-nvoff` 再启动。从同一次备份还原四个 kext、完整插件 bundle 和 NVK，并重建辅助内核集合。确认恢复成功后移除临时启动参数。

## 生成发布包

在源码仓库运行以下命令。构建步骤见仓库中的 `DEVELOPING.md`。四个输入为内核与 NVK 构建目录、Metal 插件、AIR 翻译器和视频库。

```sh
bash build/package_manual_update.sh "$OUT/inputs" "$OUT/plugin/NVMTLDriver" \
  "$OUT/xlate/libnvmtl_translate.dylib" "$OUT/nvencvt/libnvencvt.dylib" smoother-edition.tar.gz
```
