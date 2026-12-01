# Seedream Toolkit for LangChain

<img src="https://raw.githubusercontent.com/AceDataCloud/SeedreamDify/9a5ddbbfbee624fcdcaa634ef3a78c1152053ae8/_assets/icon.png" width="64" height="64" alt="Seedream" />

Submit a Seedream image generation request and retrieve the original task through Ace Data Cloud. [简体中文](https://github.com/AceDataCloud/LangChain/blob/main/packages/seedream/readme/README_zh_Hans.md)

## Install

Use Python 3.10+ and install the wheel from the [author release](https://github.com/AceDataCloud/LangChain/releases/tag/seedream-v0.1.0).

```bash
python -m pip install https://github.com/AceDataCloud/LangChain/releases/download/seedream-v0.1.0/langchain_seedream_acedatacloud-0.1.0-py3-none-any.whl
```

To install from an AceDataCloud/LangChain checkout, run:

```bash
python -m pip install ./packages/seedream
```

Copy the raw application API key from the [Applications console](https://platform.acedata.cloud/console/applications) and set `ACEDATACLOUD_API_TOKEN` in your environment. If you restrict allowed APIs, allow `/seedream/images` and `/seedream/tasks`.

## Submit and retrieve the same task

`SeedreamToolkit(client=AceAPIClient())` exposes only `seedream_retrieve_task`. Set `include_generation=True` after reviewing current prices and authorizing generation. Running the following example submits one paid generation.

```python
from langchain_acedatacloud import AceAPIClient
from langchain_seedream_acedatacloud import SeedreamToolkit

kit = SeedreamToolkit(client=AceAPIClient(), include_generation=True)
generate, retrieve = kit.get_tools()
submission = generate.invoke(
    {
        "prompt": "A paper boat on a moonlit river, watercolor",
        "model": "doubao-seedream-5-5-261028",
        "size": "2K",
    }
)
task_id = submission["task_id"]
result = retrieve.invoke({"task_id": task_id})
print(result["status"], result["terminal"], result["media_urls"])
```

Query the same `task_id` again later when `terminal` is false. Once the task is terminal, inspect `status` and final HTTPS URLs in `media_urls`. Both tools also support `ainvoke`. The toolkit submits once per generation invocation and preserves the original task ID for retrieval.

Select a model and a supported resolution tier or a pixel size such as `2048x2048`. Optional `image_urls` provide public references for a generation or edit. The tool submits a non-streaming request and asks the API for URL results.

[Public API guide](https://docs.acedata.cloud/en/guides/seedream/seedream_images) · [Usage history](https://platform.acedata.cloud/console/usages) · [Release status](https://github.com/AceDataCloud/LangChain/blob/main/RELEASE_STATUS.md)
