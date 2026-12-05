# Safari 的 WebGL

> Safari WebGL，此版本未做测试。

Safari 的 `com.apple.WebKit.GPU` 进程使用沙盒，驱动在一般 Metal 应用中工作时，WebGL 仍可能受到 GPU bundle 查找范围影响。请先验证普通 Metal 应用，再查看该进程的日志。

```sh
log show --last 5m --predicate 'process == "com.apple.WebKit.GPU"'
```

上游另有系统卷相关的实验方案。个人 fork 的手动更新包只覆盖其列出的驱动文件。
