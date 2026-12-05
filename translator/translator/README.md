# metal2vulkan 着色器翻译器

metal2vulkan 将 Apple AIR 转为 Vulkan 可加载的 SPIR-V。命令行用于独立翻译与诊断，Rust 库提供转换结果和反射信息，`translator/wrapper/` 则生成 Metal 插件调用的动态库。

```sh
cargo build --locked --release
cargo test --locked
```

转换、验证和反射的入口见 [使用指南](docs/HOWTO.md)、[架构](docs/ARCHITECTURE.md) 与 [反射接口](docs/REFLECTION.md)。许可证与署名见上层 `LICENSE`、`COPYING`。
