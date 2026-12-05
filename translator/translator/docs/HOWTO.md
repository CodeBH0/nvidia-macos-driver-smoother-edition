# 翻译和接入着色器

在翻译器目录编译后运行 `cargo run --bin metal2vulkan -- --help` 查看当前版本的输入格式、目标阶段和输出参数。转换后用 SPIR-V Tools 的 `spirv-val` 验证模块，再按实际入口名称创建 Vulkan 着色器模块。开启反射输出时，将资源与阶段接口信息随模块保存。

Rust 使用者应以 `src/lib.rs` 中公开的入口和类型为准。Vulkan 侧用反射得到的描述符集合、绑定号、类型及长度创建布局，并在提交前校验缓冲范围及纹理格式。详见 [反射接口](REFLECTION.md)。
