"""Run the public BrowseKit payout test against one local OpenAI-compatible model.

Tested with joetroyer/browsekit-reviewer at 5ad0a588484b7b886b7e14fadc840b520696e460.
Put this file next to bench.py in a checkout with its Python and npm requirements
installed and Chrome available. Use a dedicated temporary directory for browser data.
Example (from the checkout, with the model already available):
    .venv/bin/python run_local.py --port 18888 --model Qwen3.8-Flash-Next mcp screen --seed 911 --pairs 5 > paired.jsonl
    .venv/bin/python report.py paired.jsonl
Use just mcp for a text-only endpoint. Keep each model's output in its own file.
"""
import argparse
import json
import sys
import time
import urllib.request as http



def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--port", type=int, required=True)
    p.add_argument("--model", required=True)
    cfg, rest = p.parse_known_args()
    if not 1 <= cfg.port <= 65535 or not cfg.model.strip():
        p.error("Supply a local port and model ID")
    try:
        import bench
    except ModuleNotFoundError as exc:
        if exc.name != "playwright":
            raise
        p.exit(2, "Playwright is missing from this Python environment. Install requirements.txt "
                  "with .venv/bin/python -m pip and run .venv/bin/python run_local.py.\n")
    target = f"http://127.0.0.1:{cfg.port}/v1/chat/completions"
    original = http.urlopen

    def request(payload):
        return http.Request(target, json.dumps(payload).encode(), {"Content-Type": "application/json"})

    def select_endpoint(req, *args, **kwargs):
        if getattr(req, "full_url", "") == "http://127.0.0.1:18888/v1/chat/completions":
            payload = json.loads(req.data)
            payload["model"] = cfg.model
            req = request(payload)
        return original(req, *args, **kwargs)

    start = time.perf_counter()
    payload = dict(model=cfg.model, temperature=0, max_tokens=16,
                   chat_template_kwargs={"enable_thinking": False},
                   messages=[{"role": "user", "content": "Return only the word ready."}])
    with original(request(payload), timeout=540) as f:
        result = json.load(f)
    if not result.get("choices"):
        raise SystemExit("Warm-up failed. Check your endpoint and model ID.")
    print("Warm-up", cfg.model, result.get("model"), round(time.perf_counter()-start, 2), "s", file=sys.stderr)
    oldargs = sys.argv
    try:
        sys.argv = ["bench.py", *rest]
        http.urlopen = select_endpoint
        bench.main()
    finally:
        http.urlopen = original
        sys.argv = oldargs


if __name__ == "__main__":
    main()
