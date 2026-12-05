# GPU 利用率统计

> 各引擎利用率读数的专项对照，此版本未做测试。

NVAccel 从 RM 的 `PERF_GET_GPUMON_PERFMON_UTIL_SAMPLES_V2` 读取采样，在 `PerformanceStatistics` 发布核心、显存、解码与视频引擎利用率。采样无效时保留既有统计路径。V1.6 分别调整温度与利用率的采样间隔，以减少频繁查询造成的抖动。

对比桌面基线时同时记录采样间隔和后台持续渲染任务。
