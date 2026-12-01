# Wan Toolkit for LangChain

<img src="https://raw.githubusercontent.com/AceDataCloud/WanDify/df6a5a0b7fc575f2c5305bda394686b66e6c8ca1/_assets/icon.png" width="64" height="64" alt="Wan" />

Submit a Wan video generation request and retrieve the original task through Ace Data Cloud. [简体中文](https://github.com/AceDataCloud/LangChain/blob/main/packages/wan/readme/README_zh_Hans.md)

## Install

Use Python 3.10+ and install the wheel from the [author release](https://github.com/AceDataCloud/LangChain/releases/tag/wan-v0.1.0).

```bash
python -m pip install https://github.com/AceDataCloud/LangChain/releases/download/wan-v0.1.0/langchain_wan_acedatacloud-0.1.0-py3-none-any.whl
```

To install from an AceDataCloud/LangChain checkout, run:

```bash
python -m pip install ./packages/wan
```

Copy the raw application API key from the [Applications console](https://platform.acedata.cloud/console/applications) and set `ACEDATACLOUD_API_TOKEN` in your environment. If you restrict allowed APIs, allow `/wan/videos` and `/wan/tasks`.

## Submit and retrieve the same task

`WanToolkit(client=AceAPIClient())` exposes only `wan_retrieve_task`. Set `include_generation=True` after reviewing current prices and authorizing generation. Running the following example submits one paid generation.

```python
from langchain_acedatacloud import AceAPIClient
from langchain_wan_acedatacloud import WanToolkit

kit = WanToolkit(client=AceAPIClient(), include_generation=True)
generate, retrieve = kit.get_tools()
submission = generate.invoke(
    {
        "prompt": "A paper boat drifting down a quiet river",
        "model": "wan3.0-video",
        "duration": 5,
    }
)
task_id = submission["task_id"]
result = retrieve.invoke({"task_id": task_id})
print(result["status"], result["terminal"], result["media_urls"])
```

Query the same `task_id` again later when `terminal` is false. Once the task is terminal, inspect `status` and final HTTPS URLs in `media_urls`. Both tools also support `ainvoke`. The toolkit submits once per generation invocation and preserves the original task ID for retrieval.

Wan 3 accepts text, frame inputs, or reference media. Set `media` to a list of typed URL objects for frame or reference input. Wan 2.6 uses `image_url` for image-to-video and `reference_video_urls` for reference-to-video. The default model is `wan2.6-t2v`.

[Public API guide](https://docs.acedata.cloud/en/guides/wan/wan_videos) · [Usage history](https://platform.acedata.cloud/console/usages) · [Release status](https://github.com/AceDataCloud/LangChain/blob/main/RELEASE_STATUS.md)
