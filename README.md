# net-jsonrpc-router

Transport-agnostic JSON-RPC 2.0 batch dispatcher with typed method registration, notifications, and spec error codes. A Python package for networking, protocols, proxies, and parsers that runs locally, with a test suite designed to pass completely offline.

## Problem

JSON-RPC correctness lives in the error paths: parse errors, invalid requests, unknown methods, and notification silence. This router implements all of them per spec.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Dispatch a request from stdin:

```bash
printf '{"jsonrpc":"2.0","method":"add","params":[2,3],"id":1}' | net-jsonrpc-router --json
```

3. Python API:

```bash
python3 -c "from net_jsonrpc_router import JsonRpcRouter; r=JsonRpcRouter(); r.add_method('ping', lambda: 'pong'); print(r.dispatch({'jsonrpc':'2.0','method':'ping','id':1}))"
```

## Architecture

Dispatch accepts dicts, lists (batches), or raw JSON text. Params unpack positionally (list), by keyword (object), or as a single value. Notifications return `None` and are excluded from batch responses; empty batches are Invalid Request.

## Usage

```python
from net_jsonrpc_router import JsonRpcRouter

router = JsonRpcRouter()
router.add_method("add", lambda a, b: a + b)
print(router.dispatch({"jsonrpc": "2.0", "method": "add", "params": [1, 2], "id": 1}))
```

CLI flags: `--json` (pretty output); JSON-RPC payloads are read from stdin.

## License

Apache-2.0. See [LICENSE](LICENSE).
