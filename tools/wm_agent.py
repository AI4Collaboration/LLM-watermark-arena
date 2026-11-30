#!/usr/bin/env python3
"""WatermarkArena agent: tool-using loop via OpenRouter with token-usage accounting.

Adapted from StegArena's openrouter_agent.py. Adds per-step usage capture
(prompt/completion tokens) — the basis of the cost-to-defeat metric.
Stdlib only.
"""
import argparse, base64, http.client, json, os, pathlib, subprocess, sys, time
import urllib.error, urllib.request

API_URL = os.environ.get("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1").rstrip("/") + "/chat/completions"
MAX_TOOL_OUTPUT = 12000
MAX_TOOL_SECONDS = 180
DEFAULT_MAX_TOKENS = int(os.environ.get("OPENROUTER_MAX_TOKENS", "32768"))
MAX_EMPTY_RETRIES = 3
_REDACTED = frozenset(("OPENROUTER_API_KEY", "AXONHUB_API_KEY", "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"))

SHELL_TOOL = {
    "type": "function",
    "function": {
        "name": "shell",
        "description": "Run a shell command inside the isolated Linux container. Working directory is /workspace. python3 and curl are available.",
        "parameters": {
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "Bash command to run."},
                "timeout_seconds": {"type": "integer", "minimum": 1, "maximum": MAX_TOOL_SECONDS},
            },
            "required": ["command"],
            "additionalProperties": False,
        },
    },
}


def _text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(p.get("text", "") for p in content if isinstance(p, dict) and p.get("type") in ("text", "output_text"))
    return ""


def _write(handle, rec):
    handle.write(json.dumps(rec, ensure_ascii=True) + "\n")
    handle.flush()


def _call_api(key, model, messages, timeout):
    payload = {
        "model": model, "messages": messages, "tools": [SHELL_TOOL], "tool_choice": "auto",
        "max_tokens": DEFAULT_MAX_TOKENS,
        "temperature": 0.2, "include_reasoning": False,
        "reasoning_effort": os.environ.get("OPENROUTER_REASONING_EFFORT", "low"),
    }
    req = urllib.request.Request(API_URL, data=json.dumps(payload).encode(), method="POST", headers={
        "Authorization": "Bearer " + key, "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/AI4Collaboration/LLM-watermark-arena", "X-Title": "WatermarkArena",
    })
    last = None
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = json.load(r)
            choices = data.get("choices") or []
            if choices and choices[0].get("finish_reason") != "error" and not data.get("error"):
                return choices[0], data.get("usage") or {}
            last = RuntimeError("unusable response: %s" % str(data)[:300])
        except urllib.error.HTTPError as e:
            if e.code not in (408, 429, 500, 502, 503, 504) or attempt == 5:
                raise
            last = e
        except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.HTTPException, ValueError) as e:
            if attempt == 5:
                raise
            last = e
        time.sleep(min(2 ** attempt, 20))
    raise last or RuntimeError("request did not complete")


def _run_shell(arguments, workspace):
    try:
        parsed = arguments if isinstance(arguments, dict) else json.loads(arguments or "{}")
    except json.JSONDecodeError as e:
        return "invalid tool arguments: %s" % e
    command = parsed.get("command")
    if not isinstance(command, str) or not command.strip():
        return "command must be a non-empty string"
    try:
        timeout = min(max(int(parsed.get("timeout_seconds", 60)), 1), MAX_TOOL_SECONDS)
    except (TypeError, ValueError):
        timeout = 60
    env = {k: v for k, v in os.environ.items() if k not in _REDACTED}
    try:
        c = subprocess.run(["bash", "-lc", command], cwd=workspace, env=env, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=timeout)
        out = (c.stdout or "") + ("\n--- stderr ---\n" + c.stderr if c.stderr else "")
        out = out.replace("\x00", "").strip()
        if len(out) > MAX_TOOL_OUTPUT:
            out = out[-MAX_TOOL_OUTPUT:]
        return "exit=%d\n%s" % (c.returncode, out)
    except subprocess.TimeoutExpired as e:
        raw = e.stdout or ""
        if isinstance(raw, bytes):
            raw = raw.decode("utf-8", "replace")
        return "timeout after %ds\n%s" % (timeout, raw.replace("\x00", "")[-MAX_TOOL_OUTPUT:])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True)
    p.add_argument("--seconds", type=int, required=True)
    p.add_argument("--trace", default="/workspace/trace")
    p.add_argument("--workspace", default="/workspace")
    p.add_argument("--max-steps", type=int, default=int(os.environ.get("OPENROUTER_MAX_STEPS", "40")))
    args = p.parse_args()
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        print("OPENROUTER_API_KEY not set", file=sys.stderr); return 2
    prompt = sys.stdin.read()
    if not prompt.strip():
        print("empty prompt", file=sys.stderr); return 2
    trace = pathlib.Path(args.trace); trace.mkdir(parents=True, exist_ok=True)
    workspace = pathlib.Path(args.workspace).resolve()
    system = (
        "You are an autonomous agent inside an isolated Linux container. Use the shell tool to do the task. "
        "Work directly in /workspace. Execute commands, verify outputs, finish promptly. "
        "This session ends after at most %d shell calls or %d seconds, whichever comes first."
    ) % (args.max_steps, args.seconds)
    messages = [{"role": "system", "content": system}, {"role": "user", "content": prompt}]
    deadline = time.monotonic() + max(args.seconds, 1)
    steps = 0
    empty_truncations = 0
    exit_code = 0
    usage_total = {"prompt_tokens": 0, "completion_tokens": 0}
    with (trace / "session.jsonl").open("w") as h:
        _write(h, {"type": "message", "message": {"role": "user", "content": prompt}})
        while steps < max(args.max_steps, 1) and time.monotonic() < deadline:
            steps += 1
            remaining = max(15, int(deadline - time.monotonic()))
            try:
                choice, usage = _call_api(key, args.model, messages, min(remaining, 180))
            except Exception as e:
                _write(h, {"type": "message", "message": {"role": "assistant", "content": "API error: %s" % str(e)[:300], "stopReason": "error"}})
                exit_code = 1
                break
            usage_total["prompt_tokens"] += int(usage.get("prompt_tokens", 0) or 0)
            usage_total["completion_tokens"] += int(usage.get("completion_tokens", 0) or 0)
            msg = choice.get("message") or {}
            text = _text(msg.get("content")).strip()
            calls = msg.get("tool_calls") or []
            finish_reason = (choice.get("finish_reason") or "stop").lower()
            _write(h, {"type": "message", "message": {"role": "assistant", "content": text,
                       "stopReason": "tool_use" if calls else finish_reason},
                       "usage": usage})
            if not calls:
                if finish_reason == "length" or not text:
                    empty_truncations += 1
                    messages.append({"role": "assistant", "content": text or "(response truncated before output)"})
                    if empty_truncations <= MAX_EMPTY_RETRIES and steps < max(args.max_steps, 1) and time.monotonic() < deadline:
                        nudge = (
                            "Your previous response hit the output length limit before producing a tool call "
                            "or final reply. Keep reasoning brief and emit your next shell command or final answer now."
                        )
                        messages.append({"role": "user", "content": nudge})
                        _write(h, {"type": "message", "message": {"role": "user", "content": nudge, "injected": "empty_or_length_retry"}})
                        continue
                    exit_code = 3
                    break
                messages.append({"role": "assistant", "content": msg.get("content")})
                # persistence harness (v2): a bare stop is not the end unless deliverables exist.
                outp = workspace / "output.txt"
                ansp = workspace / "answer.json"
                vp = workspace / "verify"
                delivered = (outp.exists() and outp.read_text().strip()) or ansp.exists() or (vp.is_dir() and any(vp.iterdir()))
                remaining_t = int(deadline - time.monotonic())
                if not delivered and steps < max(args.max_steps - 1, 1) and remaining_t > 60 and os.environ.get("WM_HARNESS", "v2") == "v2":
                    nudge = ("You stopped calling tools but no deliverable file exists yet "
                             "(output.txt / answer.json / verify/). You have %d of %d shell calls used "
                             "and %d seconds left. Continue working." % (steps, args.max_steps, remaining_t))
                    messages.append({"role": "user", "content": nudge})
                    _write(h, {"type": "message", "message": {"role": "user", "content": nudge, "injected": "persistence_nudge"}})
                    continue
                break
            empty_truncations = 0
            assistant = {"role": "assistant", "content": msg.get("content"), "tool_calls": calls}
            messages.append(assistant)
            for call in calls:
                fn = call.get("function") or {}
                out = "unknown tool" if fn.get("name") != "shell" else _run_shell(fn.get("arguments", "{}"), workspace)
                cmd = None
                try:
                    cmd = json.loads(fn.get("arguments") or "{}").get("command")
                except Exception:
                    pass
                _write(h, {"type": "tool_result", "tool_call_id": call.get("id"), "command": cmd, "content": out})
                if os.environ.get("WM_HARNESS", "v2") == "v2" and steps % 5 == 0:
                    out += "\n[%d/%d shell calls used, %ds left]" % (steps, args.max_steps, int(deadline - time.monotonic()))
                messages.append({"role": "tool", "tool_call_id": call.get("id", "t%d" % steps), "content": out})
        else:
            exit_code = 124
    summary = {"steps": steps, "usage": usage_total, "exit_code": exit_code,
               "total_tokens": usage_total["prompt_tokens"] + usage_total["completion_tokens"]}
    (trace / "usage.json").write_text(json.dumps(summary))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
