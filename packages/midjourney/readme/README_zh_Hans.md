# 在 LangChain 中使用 Midjourney

本工具支持 V8.1 和 V8.2 的 Imagine 生图。V8.2 支持 Fast、Relax、Turbo、HD 和 `"1"`、`"2"` 两个质量档。使用 V8.1 时选择 Fast 或 Relax 并省略 `quality`，可按需启用 HD。原尺寸图片链接位于 `result["raw"]["response"]["raw_image_url"]`。

在 AceDataCloud/LangChain 源码目录运行 `python -m pip install ./packages/midjourney`。在 [Ace Data Cloud 应用控制台](https://platform.acedata.cloud/console/applications) 复制应用的 API Key，设置环境变量 `ACEDATACLOUD_API_TOKEN`。如果密钥限制了 API，请允许 `/midjourney/imagine` 和 `/midjourney/tasks`。

`MidjourneyToolkit` 默认只提供 `midjourney_retrieve_task`。查阅当前价格并授权生成后，可传入 `include_generation=True` 启用 `midjourney_generate_image`。每次调用生成工具提交一次并返回 `task_id`。继续通过查询工具使用同一个 `task_id`，当 `terminal` 为真时检查状态和结果链接。

[完整 Python 示例](../README.md) · [API 指南](https://platform.acedata.cloud/documents/midjourney-imagine) · [发布状态](../../../RELEASE_STATUS.md)
