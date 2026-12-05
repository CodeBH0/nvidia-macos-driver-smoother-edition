# 旧 macOS 的 OpenGL 实验

本目录是上游为旧系统探索的 OpenGL 路线，包含上下文框架、GL 引擎、Mesa Zink、IOKit 接合层和构建脚本。旧系统的 WindowServer 合成路径与 macOS 15/26 上的 Metal 插件不同。V1.6 的桌面性能数据来自 Metal 路径。

入口为 `build_skeleton.sh`，具体参数见各目录的构建脚本。运行样例时请使用目标系统相应的框架与部署版本。
