# NMKbdBacklight 键盘背光

此组件通过 VirtualSMC 接入键盘背光，与显示面板亮度是两条路径。构建需要 Lilu 的调试版、VirtualSMC 源码和 MacKernelSDK，`build.sh` 文件头给出了参数。运行 `build_check.sh` 可核对构建输入与导出接口；唤醒后的按键响应及亮度变化需在使用相应控制器的真机上验证。
