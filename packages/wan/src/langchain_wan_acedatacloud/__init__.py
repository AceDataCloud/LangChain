"""Wan by Ace Data Cloud: typed LangChain tools."""

from typing import ClassVar, Literal

from langchain_acedatacloud.tools import (
    AceRetrieveTool,
    AceServiceToolkit,
    AceSubmitTool,
    StrictInput,
)
from pydantic import AnyHttpUrl, BaseModel, Field, model_validator

WanModel = Literal["wan3.0-video", "wan2.6-t2v", "wan2.6-i2v", "wan2.6-i2v-flash", "wan2.6-r2v"]


class WanMedia(StrictInput):
    type: Literal[
        "first_frame",
        "last_frame",
        "reference_image",
        "reference_video",
        "reference_audio",
        "file",
        "link",
    ]
    url: AnyHttpUrl


class WanInput(StrictInput):
    prompt: str = Field(min_length=1, description="Describe the video to generate.")
    model: WanModel = "wan2.6-t2v"
    duration: int = Field(
        default=5,
        strict=True,
        ge=-1,
        le=30,
        description="Seconds: 5, 10, or 15 for Wan 2.6; 2–30 or -1 (smart duration) for Wan 3.",
    )
    resolution: Literal["480P", "720P", "1080P"] | None = None
    ratio: Literal["adaptive", "16:9", "4:3", "1:1", "3:4", "9:16"] | None = Field(
        default=None, description="Wan 3 video aspect ratio."
    )
    audio: bool | None = Field(default=None, description="Whether to generate audio.")
    image_url: AnyHttpUrl | None = Field(default=None, description="Wan 2.6 image-to-video frame.")
    reference_video_urls: list[AnyHttpUrl] | None = Field(
        default=None, min_length=1, description="Wan 2.6 reference-to-video inputs."
    )
    media: list[WanMedia] | None = Field(
        default=None,
        min_length=1,
        max_length=10,
        description="Wan 3 ordered frame URLs or a set of reference URL inputs.",
    )

    @model_validator(mode="after")
    def validate_model_parameters(self):
        if self.model == "wan3.0-video":
            if self.image_url or self.reference_video_urls:
                raise ValueError("Wan 3 accepts reference inputs through media")
            if self.duration != -1 and self.duration < 2:
                raise ValueError("Wan 3 duration must be 2–30 seconds or -1")
            if self.media:
                frame_types = {"first_frame", "last_frame"}
                supplied = [item.type for item in self.media]
                frames = frame_types.intersection(supplied)
                if frames and (frames != set(supplied) or len(frames) != len(supplied)):
                    raise ValueError("Choose one entry per frame and use frames without references")
                if "last_frame" in frames and "first_frame" not in frames:
                    raise ValueError("A last frame requires a first frame")
            return self

        if self.media or self.ratio:
            raise ValueError("media and ratio require Wan 3")
        if self.duration not in {5, 10, 15}:
            raise ValueError("Wan 2.6 duration must be 5, 10, or 15 seconds")
        if self.model == "wan2.6-t2v" and (self.image_url or self.reference_video_urls):
            raise ValueError("Wan 2.6 text-to-video accepts a prompt without visual references")
        if self.model == "wan2.6-r2v" and (self.image_url or not self.reference_video_urls):
            raise ValueError("Wan 2.6 reference-to-video requires reference video URLs")
        if self.model in {"wan2.6-i2v", "wan2.6-i2v-flash"} and (
            not self.image_url or self.reference_video_urls
        ):
            raise ValueError("Wan 2.6 image-to-video requires one first frame URL")
        return self


class WanGenerate(AceSubmitTool):
    name: str = "wan_generate_video"
    description: str = (
        "Submit one paid Wan video generation using text or model-specific references. "
        "Use the returned task ID to retrieve its result."
    )
    args_schema: type[BaseModel] = WanInput
    endpoint: ClassVar[str] = "/wan/videos"

    def payload(self, args):
        payload = super().payload(args)
        if args["model"] == "wan3.0-video":
            if "media" in args:
                payload["media"] = [{**item, "url": str(item["url"])} for item in args["media"]]
            return payload

        payload["action"] = "text2video" if args["model"] == "wan2.6-t2v" else "image2video"
        if "image_url" in args:
            payload["image_url"] = str(args["image_url"])
        if "reference_video_urls" in args:
            payload["reference_video_urls"] = [str(url) for url in args["reference_video_urls"]]
        return payload


class WanRetrieveTask(AceRetrieveTool):
    name: str = "wan_retrieve_task"
    description: str = (
        "Query an existing Wan task by its original ID without submitting generation."
    )
    endpoint: ClassVar[str] = "/wan/tasks"


class WanToolkit(AceServiceToolkit):
    """Wan generation and same-ID retrieval. Generation requires application opt-in."""

    submit_tool: ClassVar[type[AceSubmitTool]] = WanGenerate
    retrieve_tool: ClassVar[type[AceRetrieveTool]] = WanRetrieveTask
