"""Minimal newline-delimited JSON-RPC over local stdio."""

import json
import select
import subprocess


class Browser:
    def __init__(self, command=None):
        self.proc = subprocess.Popen(
            command
            or [
                "node",
                "node_modules/@playwright/mcp/cli.js",
                "--isolated",
                "--headless",
                "--browser",
                "chrome",
                "--viewport-size",
                "900x600",
                "--output-dir",
                "traces",
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            bufsize=0,
        )
        self.seq = 0
        self.rpc(
            "initialize",
            {
                "protocolVersion": "2025-06-18",
                "capabilities": {},
                "clientInfo": {"name": "payout", "version": "1"},
            },
        )
        self.rpc("notifications/initialized", {}, True)

    def rpc(self, method, params, notify=False):
        self.seq += 1
        msg = {"jsonrpc": "2.0", "method": method, "params": params}
        if not notify:
            msg["id"] = self.seq
        self.proc.stdin.write((json.dumps(msg) + "\n").encode())
        if notify:
            return
        while select.select([self.proc.stdout], [], [], 20)[0]:
            reply = json.loads(self.proc.stdout.readline())
            if reply.get("id") == self.seq:
                if "error" in reply:
                    raise RuntimeError("rpc " + method)
                return reply["result"]
        raise TimeoutError(method)

    def tool(self, name, **kwargs):
        result = self.rpc(
            "tools/call", {"name": "browser_" + name, "arguments": kwargs}
        )
        if result.get("isError"):
            raise RuntimeError("tool " + name)
        return "\n".join(c["text"] for c in result["content"] if c["type"] == "text")

    def close(self):
        self.proc.stdin.close()
        try:
            self.proc.wait(timeout=4)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
