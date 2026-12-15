import json

from net_jsonrpc_router import JsonRpcRouter
from net_jsonrpc_router.cli import main


def make_router():
    router = JsonRpcRouter()
    router.add_method("add", lambda a, b: a + b)
    router.add_method("echo", lambda value: value)
    return router


def test_single_and_batch():
    router = make_router()
    single = router.dispatch({"jsonrpc": "2.0", "method": "add", "params": [1, 2], "id": 1})
    assert single == {"jsonrpc": "2.0", "result": 3, "id": 1}
    batch = router.dispatch(
        [
            {"jsonrpc": "2.0", "method": "echo", "params": {"value": "hi"}, "id": "a"},
            {"jsonrpc": "2.0", "method": "add", "params": [1, 1]},
            {"jsonrpc": "2.0", "method": "nope", "id": 9},
        ]
    )
    assert len(batch) == 2
    assert batch[0]["result"] == "hi"
    assert batch[1]["error"]["code"] == -32601


def test_errors_and_notifications():
    router = make_router()
    assert router.dispatch("not json")["error"]["code"] == -32700
    assert router.dispatch({"method": "add", "id": 1})["error"]["code"] == -32600
    assert (
        router.dispatch({"jsonrpc": "2.0", "method": "add", "params": [], "id": 2})["error"]["code"]
        == -32603
    )
    assert router.dispatch({"jsonrpc": "2.0", "method": "echo", "params": {"value": 1}}) is None


def test_cli(monkeypatch, capsys):
    import io

    payload = '{"jsonrpc":"2.0","method":"add","params":[2,3],"id":1}'
    monkeypatch.setattr("sys.stdin", io.StringIO(payload))
    assert main(["--json"]) == 0
    assert json.loads(capsys.readouterr().out)["result"] == 5
