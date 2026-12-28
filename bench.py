import argparse
import base64
import json
import re
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from time import perf_counter, sleep

from playwright.sync_api import sync_playwright

from grader import expected, grade
from mcp_client import Browser

HTML = Path("fixture.html").read_bytes()


class Fixture(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if not re.fullmatch(r"/\?\d+", self.path):
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(HTML)


def ms(start):
    return round((perf_counter() - start) * 1000, 2)


def decide(obs, result):
    prompt = (
        'Return JSON only {"action":"Refresh","rows":[]}. If Previous batch use Refresh and no rows. '
        "For Current page 1 use Next, for Current page 2 use Done. On either Current page "
        'copy all three visible data rows as [["00001","Paid",123], ...] preserving leading zeros, '
        "exact status case and integer cents. Ignore disabled buttons."
    )
    if result["mode"] == "choice":
        prompt = (
            'Return JSON only {"action":"Refresh"}. If Previous batch use Refresh. '
            "For Current page 1 use Next, for Current page 2 use Done. Ignore disabled buttons."
        )
    content = [{"type": "text", "text": prompt}]
    if isinstance(obs, bytes):
        url = "data:image/png;base64," + base64.b64encode(obs).decode()
        content.append({"type": "image_url", "image_url": {"url": url}})
    else:
        content.append({"type": "text", "text": obs})
    payload = {
        "model": "Qwen3.8-Flash-Next",
        "temperature": 0,
        "max_tokens": 180,
        "chat_template_kwargs": {"enable_thinking": False},
        "messages": [{"role": "user", "content": content}],
    }
    req = urllib.request.Request(
        "http://127.0.0.1:18888/v1/chat/completions",
        json.dumps(payload).encode(),
        {"Content-Type": "application/json"},
    )
    result["calls"] += 1
    with urllib.request.urlopen(req, timeout=25) as response:
        data = json.load(response)
    result["tokens"] += data["usage"]["total_tokens"]
    answer = data["choices"][0]["message"]["content"].strip()
    return json.loads(answer.removeprefix("```json").removesuffix("```").strip())


def run(mode, seed, url, browser, mcp):
    r = {
        "mode": mode,
        "seed": seed,
        "expected": expected(seed),
        "actual": [],
        "events": [],
        "calls": 0,
        "tokens": 0,
        "hosted_usd": 0,
        "stale_actions": 0,
        "passed": False,
    }
    page = None
    start = perf_counter()
    stage = "navigate"
    try:
        if mcp:
            mcp.tool("navigate", url=url)
        else:
            page = browser.new_page(viewport={"width": 900, "height": 600})
            page.set_default_timeout(3500)
            page.goto(url)
        for index, (state, want) in enumerate(
            zip(
                ["Previous batch", "Current page 1 of 2", "Current page 2 of 2"],
                ["Refresh", "Next", "Done"],
            )
        ):
            stage = "wait " + state
            if mode != "unsafe":
                if mcp:
                    until = perf_counter() + 4
                    while state not in (obs := mcp.tool("snapshot")):
                        if perf_counter() > until:
                            raise TimeoutError
                        sleep(0.03)
                else:
                    page.get_by_text(state, exact=True).wait_for()
            stage = "decide " + state
            if mode in ("screen", "choice"):
                obs = page.screenshot()
            t = perf_counter()
            if mode in ("screen", "mcp"):
                d = decide(obs, r)
                action, rows = d["action"], d["rows"]
            else:
                action = decide(obs, r)["action"] if mode == "choice" else want
                inference = ms(t)
                rows = (
                    []
                    if not index
                    else page.locator("tbody tr").evaluate_all(
                        "rs=>rs.map(r=>[r.cells[0].innerText,r.cells[1].innerText,+r.cells[2].innerText])"
                    )
                )
            duration = inference if mode == "choice" else ms(t)
            if not isinstance(rows, list) or any(
                not isinstance(a, list)
                or len(a) != 3
                or not re.fullmatch("[0-9]{1,8}", str(a[0]))
                or a[1] not in ("Paid", "Held", "Pending")
                or type(a[2]) is not int
                for a in rows
            ):
                raise ValueError
            event = {
                "state": state if mcp else page.locator("p").inner_text(),
                "action": action
                if action in ("Refresh", "Next", "Done")
                else "invalid",
                "rows": rows,
                "decision_ms": duration,
                "at_ms": ms(start),
            }
            r["events"].append(event)
            if event["state"] != state:
                r["stale_actions"] += 1
            if action != want or (not index and rows):
                raise ValueError
            for row in rows:
                if row in r["actual"] and index == 2 and row in r["events"][1]["rows"]:
                    continue
                r["actual"].append(row)
            if action == "Done":
                break
            stage = "click " + action
            if mcp:
                ref = re.search(
                    r'button "' + action + r'" \[ref=((?:f\d+)?e\d+)\]', obs
                )
                if not ref:
                    raise ValueError
                mcp.tool("click", target=ref[1])
            else:
                page.get_by_role("button", name=action, exact=True).click()
        r["passed"] = grade(seed, r["actual"]) and not r["stale_actions"]
    except Exception as exc:  # noqa: BLE001 - record a failed trial without logging model content
        r["error"] = (
            stage
            + " "
            + type(exc).__name__
            + (" " + str(exc.code) if hasattr(exc, "code") else "")
        )
    finally:
        r["ms"] = ms(start)
        if page:
            page.close()
    return r


def main():
    p = argparse.ArgumentParser()
    p.add_argument(
        "modes", nargs="+", choices=["floor", "unsafe", "screen", "mcp", "choice"]
    )
    p.add_argument("--seed", type=int, default=41)
    p.add_argument("--pairs", type=int, default=5)
    args = p.parse_args()
    with (
        ThreadingHTTPServer(("127.0.0.1", 0), Fixture) as server,
        sync_playwright() as pw,
    ):
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(channel="chrome")
        mcp = Browser() if "mcp" in args.modes else None
        try:
            for i in range(args.pairs):
                seed = args.seed + i
                for mode in args.modes[:: (-1 if i % 2 else 1)]:
                    result = run(
                        mode,
                        seed,
                        f"http://127.0.0.1:{server.server_port}/?{seed}",
                        browser,
                        mcp if mode == "mcp" else None,
                    )
                    result.update(order=i + 1, chrome=browser.version)
                    print(json.dumps(result), flush=True)
        finally:
            if mcp:
                mcp.close()
            browser.close()
            server.shutdown()


if __name__ == "__main__":
    main()
