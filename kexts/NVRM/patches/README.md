# NVIDIA RM 与 NVKMS 补丁

`build/build_rm620.sh` 会将本目录的补丁按文件名顺序应用到 620.70.06 的干净源码。文件名前缀保留了补丁引入时的版本。主要改动涉及显示任务完成通知、启动失败时的定时器清理、显示模式与缩放、YUV 4:2:0 及色彩范围。

使用 `bash tools/test_patch_chain.sh <干净的 OGKM 源码目录>` 验证完整链。
