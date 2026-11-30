# 在 LangChain 中使用 Seedream

选择模型及其支持的分辨率，或传入 `2048x2048` 等像素尺寸。`image_urls` 可指定公开可访问的参考图，用于生成或编辑。工具固定用非流式请求并返回图片 URL。

用 Python 3.10 或更新版本从[作者发行](https://github.com/AceDataCloud/LangChain/releases/tag/seedream-v0.1.0)安装。

```bash
python -m pip install https://github.com/AceDataCloud/LangChain/releases/download/seedream-v0.1.0/langchain_seedream_acedatacloud-0.1.0-py3-none-any.whl
```

在 [Ace Data Cloud 应用控制台](https://platform.acedata.cloud/console/applications) 复制应用的 API Key，设置环境变量 `ACEDATACLOUD_API_TOKEN`。如果密钥限制了 API，请允许 `/seedream/images` 和 `/seedream/tasks`。

`SeedreamToolkit` 默认只提供 `seedream_retrieve_task`。查阅当前价格并授权生成后，可传入 `include_generation=True` 启用 `seedream_generate_image`。每次调用生成工具提交一次并返回 `task_id`。继续通过查询工具使用同一个 `task_id`，当 `terminal` 为真时检查状态和结果链接。

[完整 Python 示例](../README.md) · [API 指南](https://docs.acedata.cloud/en/guides/seedream/seedream_images) · [发布状态](../../../RELEASE_STATUS.md)
