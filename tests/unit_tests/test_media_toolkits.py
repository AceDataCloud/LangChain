"""Verify provider-specific schemas and exact wire requests with the LangChain runtime."""

import json

import httpx
import pytest
from langchain_acedatacloud import AceAPIClient
from langchain_midjourney_acedatacloud import MidjourneyToolkit
from langchain_seedream_acedatacloud import SeedreamToolkit
from langchain_veo_acedatacloud import VeoToolkit
from langchain_wan_acedatacloud import WanToolkit
from pydantic import ValidationError

FIRST = "https://example.org/first.png"
LAST = "https://example.org/last.png"
VIDEO = "https://example.org/reference.mp4"
PROMPT = "A quiet sunrise"


@pytest.mark.parametrize(
    "toolkit_class,slug,path,fields,expected,response,media_url",
    [
        (
            VeoToolkit,
            "veo",
            "/veo/videos",
            {"model": "veo31-fast-ingredients", "image_urls": [FIRST, LAST]},
            {
                "model": "veo31-fast-ingredients",
                "image_urls": [FIRST, LAST],
                "aspect_ratio": "16:9",
                "action": "ingredients2video",
            },
            {"success": True, "data": [{"video_url": VIDEO}]},
            VIDEO,
        ),
        (
            MidjourneyToolkit,
            "midjourney",
            "/midjourney/imagine",
            {"version": "8.2", "mode": "turbo", "hd": True, "quality": "2"},
            {"version": "8.2", "mode": "turbo", "hd": True, "quality": "2", "action": "generate"},
            {"success": True, "progress": 100, "image_url": FIRST, "raw_image_url": LAST},
            FIRST,
        ),
        (
            SeedreamToolkit,
            "seedream",
            "/seedream/images",
            {"model": "doubao-seedream-5-5-261028", "size": "1.5K", "image_urls": [FIRST]},
            {
                "model": "doubao-seedream-5-5-261028",
                "size": "1.5K",
                "image": [FIRST],
                "response_format": "url",
                "stream": False,
            },
            {"success": True, "data": [{"image_url": LAST}]},
            LAST,
        ),
        (
            WanToolkit,
            "wan",
            "/wan/videos",
            {
                "model": "wan3.0-video",
                "duration": 8,
                "ratio": "9:16",
                "media": [
                    {"type": "first_frame", "url": FIRST},
                    {"type": "last_frame", "url": LAST},
                ],
            },
            {
                "model": "wan3.0-video",
                "duration": 8,
                "ratio": "9:16",
                "media": [
                    {"type": "first_frame", "url": FIRST},
                    {"type": "last_frame", "url": LAST},
                ],
            },
            {"success": True, "state": "completed", "video_url": VIDEO},
            VIDEO,
        ),
    ],
    ids=["veo", "midjourney", "seedream", "wan"],
)
async def test_media_toolkit_submission_pending_and_terminal(
    toolkit_class, slug, path, fields, expected, response, media_url
):
    calls = []
    task_path = f"/{slug}/tasks"
    task_id = "owned-task"

    def handler(request):
        body = json.loads(request.content)
        calls.append((request.url.path, body))
        assert request.url.host == "api.acedata.cloud"
        assert request.headers["authorization"] == "Bearer offline-app-key"
        if request.url.path == path:
            assert body == {"prompt": PROMPT, "async": True, **expected}
            return httpx.Response(200, json={"task_id": task_id, "success": True})
        assert request.url.path == task_path
        assert body == {"id": task_id, "action": "retrieve"}
        record = {"id": task_id, "response": response}
        if len(calls) == 3:
            record["finished_at"] = 123
        return httpx.Response(200, json=record)

    transport = httpx.MockTransport(handler)
    with httpx.Client(transport=transport) as http_client:
        async with httpx.AsyncClient(transport=transport) as http_async_client:
            client = AceAPIClient(
                "offline-app-key", http_client=http_client, http_async_client=http_async_client
            )
            assert [tool.name for tool in toolkit_class(client=client).get_tools()] == [
                f"{slug}_retrieve_task"
            ]
            generate, retrieve = toolkit_class(client=client, include_generation=True).get_tools()
            schema = generate.tool_call_schema.model_json_schema()
            assert not (
                {"client", "api_token", "callback_url", "async"} & schema["properties"].keys()
            )
            submitted = await generate.ainvoke({"prompt": PROMPT, **fields})
            assert submitted["task_id"] == task_id and submitted["status"] == "pending"
            pending = retrieve.invoke({"task_id": submitted["task_id"]})
            assert pending["terminal"] is False and pending["media_urls"] == []
            result = await retrieve.ainvoke({"task_id": submitted["task_id"]})
            assert result["terminal"] is True and result["status"] == "succeeded"
            assert result["media_urls"] == [media_url]
            assert result["raw"]["response"] == response
    assert [endpoint for endpoint, _ in calls] == [path, task_path, task_path]


@pytest.mark.parametrize(
    "toolkit_class,fields,expected",
    [
        (VeoToolkit, {}, {"action": "text2video", "model": "veo31-fast", "aspect_ratio": "16:9"}),
        (
            VeoToolkit,
            {"image_urls": [FIRST, LAST], "model": "veo31", "resolution": "4k"},
            {
                "image_urls": [FIRST, LAST],
                "model": "veo31",
                "resolution": "4k",
                "action": "image2video",
                "aspect_ratio": "16:9",
            },
        ),
        (
            MidjourneyToolkit,
            {"version": "8.1", "mode": "relax"},
            {"version": "8.1", "mode": "relax", "action": "generate", "hd": False},
        ),
        (
            SeedreamToolkit,
            {"size": "2048x2048"},
            {
                "model": "doubao-seedream-5-0-lite-260128",
                "size": "2048x2048",
                "response_format": "url",
                "stream": False,
            },
        ),
        (WanToolkit, {}, {"model": "wan2.6-t2v", "action": "text2video", "duration": 5}),
        (
            WanToolkit,
            {"model": "wan2.6-i2v", "image_url": FIRST, "resolution": "720P"},
            {
                "model": "wan2.6-i2v",
                "image_url": FIRST,
                "action": "image2video",
                "duration": 5,
                "resolution": "720P",
            },
        ),
        (
            WanToolkit,
            {"model": "wan2.6-r2v", "reference_video_urls": [VIDEO]},
            {
                "model": "wan2.6-r2v",
                "reference_video_urls": [VIDEO],
                "action": "image2video",
                "duration": 5,
            },
        ),
    ],
)
def test_other_supported_request_modes(toolkit_class, fields, expected):
    calls = []

    def handler(request):
        calls.append(json.loads(request.content))
        return httpx.Response(200, json={"task_id": "owned-task"})

    with httpx.Client(transport=httpx.MockTransport(handler)) as http_client:
        client = AceAPIClient("offline-app-key", http_client=http_client)
        generate = toolkit_class(client=client, include_generation=True).get_tools()[0]
        assert generate.invoke({"prompt": PROMPT, **fields})["task_id"] == "owned-task"
    assert calls == [{"prompt": PROMPT, "async": True, **expected}]


@pytest.mark.parametrize(
    "toolkit_class,fields",
    [
        (VeoToolkit, {"model": "veo31-fast-ingredients"}),
        (VeoToolkit, {"image_urls": [FIRST, LAST, FIRST]}),
        (VeoToolkit, {"resolution": "4k"}),
        (MidjourneyToolkit, {"version": "8.1", "mode": "turbo"}),
        (MidjourneyToolkit, {"version": "8.1", "quality": "2"}),
        (MidjourneyToolkit, {"model": "8.2"}),
        (SeedreamToolkit, {"model": "doubao-seedream-5-0-flash-260915", "size": "4K"}),
        (SeedreamToolkit, {"image_urls": ["file:///tmp/image.png"]}),
        (WanToolkit, {"model": "wan2.6-i2v"}),
        (WanToolkit, {"model": "wan2.6-r2v", "reference_video_urls": [VIDEO], "duration": 30}),
        (WanToolkit, {"model": "wan3.0-video", "duration": 1}),
        (WanToolkit, {"model": "wan3.0-video", "media": [{"type": "last_frame", "url": LAST}]}),
        (
            WanToolkit,
            {
                "model": "wan3.0-video",
                "media": [
                    {"type": "first_frame", "url": FIRST},
                    {"type": "reference_video", "url": VIDEO},
                ],
            },
        ),
    ],
)
def test_rejects_bad_generation_arguments_before_http(toolkit_class, fields):
    def handler(request):
        pytest.fail(f"Invalid tool inputs made a request to {request.url.path}")

    with httpx.Client(transport=httpx.MockTransport(handler)) as http_client:
        client = AceAPIClient("offline-app-key", http_client=http_client)
        generate = toolkit_class(client=client, include_generation=True).get_tools()[0]
        with pytest.raises(ValidationError):
            generate.invoke({"prompt": PROMPT, **fields})
