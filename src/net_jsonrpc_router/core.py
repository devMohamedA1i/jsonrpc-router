"""Transport-agnostic JSON-RPC 2.0 router with batching and notifications."""

from __future__ import annotations

import json


class InvalidParams(Exception):
    pass


class RpcError(Exception):
    def __init__(self, code, message, data=None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.data = data


class JsonRpcRouter:
    def __init__(self):
        self.methods = {}

    def register(self, name=None):
        def decorator(fn):
            self.methods[name or fn.__name__] = fn
            return fn

        return decorator

    def add_method(self, name, fn):
        self.methods[str(name)] = fn
        return fn

    def _error(self, code, message, request_id, data=None):
        error = {"code": code, "message": message}
        if data is not None:
            error["data"] = data
        return {"jsonrpc": "2.0", "error": error, "id": request_id}

    def _dispatch_one(self, request):
        if not isinstance(request, dict):
            return self._error(-32600, "Invalid Request", None)
        request_id = request.get("id")
        is_notification = "id" not in request
        if request.get("jsonrpc") != "2.0" or not isinstance(request.get("method"), str):
            return None if is_notification else self._error(-32600, "Invalid Request", request_id)
        method = request["method"]
        params = request.get("params")
        handler = self.methods.get(method)
        if handler is None:
            return None if is_notification else self._error(-32601, "Method not found", request_id)
        try:
            if isinstance(params, list):
                result = handler(*params)
            elif isinstance(params, dict):
                result = handler(**params)
            elif params is None:
                result = handler()
            else:
                result = handler(params)
        except InvalidParams as exc:
            return (
                None
                if is_notification
                else self._error(-32602, "Invalid params", request_id, str(exc))
            )
        except RpcError as exc:
            return (
                None
                if is_notification
                else self._error(exc.code, exc.message, request_id, exc.data)
            )
        except Exception as exc:
            return (
                None
                if is_notification
                else self._error(-32603, "Internal error", request_id, str(exc))
            )
        if is_notification:
            return None
        return {"jsonrpc": "2.0", "result": result, "id": request_id}

    def dispatch(self, payload):
        if isinstance(payload, (str, bytes)):
            try:
                payload = json.loads(payload)
            except (ValueError, TypeError):
                return self._error(-32700, "Parse error", None)
        if isinstance(payload, list):
            if not payload:
                return self._error(-32600, "Invalid Request", None)
            responses = []
            for item in payload:
                response = self._dispatch_one(item)
                if response is not None:
                    responses.append(response)
            return responses if responses else None
        return self._dispatch_one(payload)

    def handle_text(self, text):
        return json.dumps(self.dispatch(text))
