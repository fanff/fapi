#!/usr/bin/env python3
"""Search and manage Vast.ai GPU instances for Fapi using the official vastai SDK."""

import argparse
import json
import os
import sys

from pathlib import Path

import dotenv
from vastai import VastAI

ROOT = Path(__file__).resolve().parent
dotenv.load_dotenv(ROOT / ".env")

DEFAULT_IMAGE = "pytorch/pytorch:2.1.0-cuda12.1-cudnn8-runtime"
DEFAULT_ONSTART = "bash -c 'cd /workspace/fapi && bash vastai_wisper.sh'"


def _client() -> VastAI:
    api_key = os.getenv("VAST_API_KEY") or os.getenv("VASTAI_API_KEY")
    return VastAI(api_key=api_key) if api_key else VastAI()


def cmd_search(args: argparse.Namespace) -> None:
    vast = _client()
    offers = vast.search_offers(
        query=args.query,
        order=args.order,
        limit=args.limit,
        raw=True,
    )
    print(json.dumps(offers, indent=2))


def cmd_launch(args: argparse.Namespace) -> None:
    vast = _client()
    result = vast.launch_instance(
        gpu_name=args.gpu,
        num_gpus=str(args.num_gpus),
        image=args.image,
        disk=args.disk,
        order=args.order,
        limit=args.limit,
        onstart_cmd=args.onstart,
        runtype=args.runtype,
        label=args.label,
    )
    print(json.dumps(result, indent=2))


def cmd_instances(_args: argparse.Namespace) -> None:
    vast = _client()
    instances = vast.show_instances(raw=True)
    print(json.dumps(instances, indent=2))


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Manage Vast.ai instances for Fapi (official vastai Python SDK).",
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="Vast.ai API key (default: VAST_API_KEY, VASTAI_API_KEY, or ~/.vast_api_key)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    search = sub.add_parser("search", help="List GPU offers")
    search.add_argument(
        "--query",
        default="rentable=True verified=True",
        help='Offer query, e.g. "gpu_name=RTX_4090 num_gpus=1"',
    )
    search.add_argument("--order", default="dph", help="Sort order (e.g. dph, score-)")
    search.add_argument("--limit", type=int, default=5)
    search.set_defaults(func=cmd_search)

    launch = sub.add_parser("launch", help="Launch the best matching offer")
    launch.add_argument("--gpu", default="RTX_3090", help="GPU model name")
    launch.add_argument("--num-gpus", type=int, default=1)
    launch.add_argument("--image", default=DEFAULT_IMAGE)
    launch.add_argument("--disk", type=float, default=20)
    launch.add_argument("--order", default="dph")
    launch.add_argument("--limit", type=int, default=3)
    launch.add_argument("--onstart", default=DEFAULT_ONSTART)
    launch.add_argument("--runtype", default="ssh")
    launch.add_argument("--label", default="fapi")
    launch.set_defaults(func=cmd_launch)

    instances = sub.add_parser("instances", help="Show your running instances")
    instances.set_defaults(func=cmd_instances)

    args = parser.parse_args()
    if args.api_key:
        os.environ["VAST_API_KEY"] = args.api_key
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
