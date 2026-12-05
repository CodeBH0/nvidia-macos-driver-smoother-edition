# 构建与测试

构建机需要 macOS、Xcode 和支持 x86_64 目标的工具链。内核使用 NVIDIA Open GPU Kernel Modules 620.70.06，NVK 使用 610.57.04 的头文件和 `nvk/MESA_BASE` 指定的 Mesa。NVK 还需要 Meson、Ninja、LLVM、Rust 和 SPIR-V 工具。具体环境变量列在 `build/build_nvk.sh` 的文件头。

## 内核组件和 NVK

以绝对路径设置 `OGKM620_SOURCE`、`OGKM610_SOURCE`、`MESA_GIT` 和 `OUT`。副本与构建产物都放在 `OUT`。

```sh
mkdir -p "$OUT/rm"
bash build/build_rm620.sh "$OUT/rm" "$OGKM620_SOURCE"
bash build/build_kms620.sh "$OUT/rm"
NM_OGKM620="$OUT/rm/ogkm-620.70.06" NM_OGKM620_PRISTINE="$OGKM620_SOURCE" \
NM_OGKM610="$OGKM610_SOURCE" NM_MESA_GIT="$MESA_GIT" STEPS="nvrm fb accel agdc nvk" \
bash build/build_release_inputs.sh "$OUT/inputs"
```

`build/build_release_inputs.sh` 读取已提交的源码。macOS 15 与 26 各有一份 NVAccel，改动 VRAM 或 GPU VA ABI 后须与 NVRM、NVRMFB 同时重编。3.1 构建默认应用 LOQ、VA 复用与 60 Hz Low 帧补丁。

## Metal 插件与翻译器

`build/build_plugin_release.sh` 和 `build/build_xlate_release.sh` 接收 Git 版本和输出目录，在配置好的构建机上产出插件与翻译器。脚本文件头列出远程构建环境。也可参照脚本中的 `xcrun clang` 和 `cargo build --locked --release --target x86_64-apple-darwin` 命令在本机编译。视频编解码库由 `build/build_nvencvt.sh` 构建。

在已配置的构建机上执行以下命令，将三项产物放在打包命令使用的位置。

```sh
REV=$(git rev-parse HEAD)
bash build/build_plugin_release.sh "$REV" "$OUT/plugin"
bash build/build_xlate_release.sh "$REV" "$OUT/xlate"
bash build/build_nvencvt.sh "$REV" "$OUT/nvencvt"
```

## 打包与测试

### 增量包

普通模式使用内核与 NVK 输出、Metal 插件、翻译器和视频库。命令见 [增量包手动安装与恢复](docs/MANUAL-INSTALL.md)。

### 完整包（实验版）

完整包从相同的独立构建输出组装，增加干净的插件元数据、AIR 解码器和 LLVM 运行库。构建机和目标系统均可在没有 NullMoth 安装的状态下使用对应流程。

用 LLVM 22.1.8 的源码和 Ninja 构建 macOS 15.0 起用的 x86_64 运行库。关闭 zlib 与 zstd，使库仅链接 macOS 自带的动态库。将 `LLVM_SOURCE` 指向 LLVM 项目的源码树，`OUT` 指向构建输出目录。

```sh
cmake -S "$LLVM_SOURCE/llvm" -B "$OUT/llvm-build" -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$OUT/llvm" \
  -DCMAKE_OSX_ARCHITECTURES=x86_64 -DCMAKE_OSX_DEPLOYMENT_TARGET=15.0 \
  -DLLVM_TARGETS_TO_BUILD=X86 -DLLVM_BUILD_LLVM_DYLIB=ON \
  -DLLVM_ENABLE_ZLIB=OFF -DLLVM_ENABLE_ZSTD=OFF
cmake --build "$OUT/llvm-build" --target LLVM llvm-as
cmake --install "$OUT/llvm-build" --component LLVM
cmake --install "$OUT/llvm-build" --component llvm-as

bash build/package_manual_update.sh --full "$OUT/llvm" "$LLVM_SOURCE/llvm/LICENSE.TXT" \
  "$OUT/inputs" "$OUT/plugin/NVMTLDriver" "$OUT/xlate/libnvmtl_translate.dylib" \
  "$OUT/nvencvt/libnvencvt.dylib" smoother-edition-full.tar.gz
```

构建会签署用户态二进制和完整插件，执行 LLVM 解码检查，并在压缩包内附带固件获取、安装和卸载脚本。完整包暂未经过实机安装或卸载测试。见 [完整包安装与卸载](docs/FULL-INSTALL.md)。

### 主机测试

```sh
python3 tools/run_all_tests.py
```

主机测试使用 Python、Xcode 和 Vulkan 头文件，部分测试还需已编译的翻译器或 NVIDIA 头文件。有历史对照的测试依赖相应的 Git 对象。真机验证用 [性能记录](docs/PERFORMANCE.md) 中的显示设置与负载复测。
