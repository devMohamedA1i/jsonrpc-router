"""CLI for net-jsonrpc-router."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import JsonRpcRouter


def build_router():
    router = JsonRpcRouter()

    @router.register("ping")
    def ping():
        return "pong"

    @router.register("add")
    def add(a, b):
        return a + b

    @router.register("echo")
    def echo(value):
        return value

    return router


def build_parser():
    p = argparse.ArgumentParser(
        prog="net-jsonrpc-router", description="Dispatch JSON-RPC requests from stdin."
    )
    p.add_argument("--json", action="store_true", help="pretty-print responses")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    router = build_router()
    text = sys.stdin.read()
    response = router.dispatch(text)
    if response is None:
        return 0
    print(json.dumps(response, indent=2) if args.json else json.dumps(response))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
