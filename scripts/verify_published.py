"""Install/import exact public packages without credentials or API requests."""

import argparse
import importlib
import importlib.metadata
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    catalog = json.loads((ROOT / "catalog.json").read_text())
    known_services = {entry["slug"]: entry for entry in catalog["services"]}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", default="0.1.0rc1")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--all-services", action="store_true")
    selection.add_argument(
        "--service",
        choices=["core", *known_services],
        help="Verify one independently versioned service; its core dependency is resolved by pip",
    )
    parser.add_argument("--install", choices=["pypi", "github"])
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:rc[0-9]+)?", args.version):
        raise SystemExit("Expected an exact release version")

    services = [
        ("happyhorse", "HappyHorse"),
        ("gpt_image", "GPTImage"),
        ("nano_banana", "NanoBanana"),
    ]
    if args.all_services or args.service:
        services += [("suno", "Suno"), ("seedance", "Seedance")]
    selected = known_services.get(args.service)
    if args.service:
        services = (
            [(args.service.replace("-", "_"), selected["toolkit"].removesuffix("Toolkit"))]
            if selected
            else []
        )
    tag_prefix = selected.get("github_release_tag_prefix", "v") if selected else "v"
    tag = tag_prefix + args.version
    packages = (["langchain-acedatacloud"] if args.service in (None, "core") else []) + [
        "langchain-" + slug.replace("_", "-") + "-acedatacloud" for slug, _ in services
    ]
    if args.install:
        targets = (
            [name + "==" + args.version for name in packages]
            if args.install == "pypi"
            else [
                "https://github.com/AceDataCloud/LangChain/releases/download/"
                + tag
                + "/"
                + name.replace("-", "_")
                + "-"
                + args.version
                + "-py3-none-any.whl"
                for name in packages
            ]
        )
        subprocess.run([sys.executable, "-m", "pip", "install", *targets], check=True)
    for name in packages:
        assert importlib.metadata.version(name) == args.version
        print(name, "installed version verified")
    runtime = importlib.import_module("langchain_acedatacloud")
    assert runtime.ChatAceDataCloud.__name__ == "ChatAceDataCloud"
    for slug, class_prefix in services:
        module = importlib.import_module("langchain_" + slug + "_acedatacloud")
        toolkit_class = getattr(module, class_prefix + "Toolkit")
        toolkit = toolkit_class(client=runtime.AceAPIClient("offline-placeholder"))
        assert len(toolkit.get_tools()) == 1
        print(toolkit_class.__name__, toolkit.get_tools()[0].name)


if __name__ == "__main__":
    main()
