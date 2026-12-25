#!/usr/bin/env python3
"""Independent cross-check for Blood Mind, tier (a): the mechanics.

A second implementation in Python of the request builder (with the same
JSON escaping), the reply decode, and the FNV-1a 64 digest. It runs the
Blood binary against the court's Blood Mock serving a chat-completion
fixture, and checks the fences: the Gate denial and the prompt bound.

Tier (b) — the live Terratran1 endpoint — is not part of this check.
The endpoint does not answer from this VM by any path (an environment
finding, recorded in the chapter). This script proves the mechanics
against the fixture, and claims nothing more.

Usage: python3 mind.py check
Every line must read AGREE.
"""

import json
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
MOCK = os.path.join(HERE, "..", "blood-mock", "blood_mock")
MIND = os.path.join(HERE, "blood_mind")
PORT = 8797
ENDPOINT = f"http://127.0.0.1:{PORT}/v1/chat/completions"


def fnv1a64(data: bytes) -> int:
    h = 14695981039346656037
    for b in data:
        h = ((h ^ b) * 1099511628211) % (1 << 64)
    return h


def json_escape(value: str) -> str:
    out = []
    for ch in value:
        o = ord(ch)
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif o < 32:
            out.append(f"\\u00{o:02x}")
        else:
            out.append(ch)
    return "".join(out)


def build_request(prompt: str) -> str:
    return ('{"model":"local","messages":[{"role":"user","content":"'
            + json_escape(prompt) + '"}],"temperature":0}')


def run_mind(args):
    return subprocess.run([MIND] + args, capture_output=True, text=True, timeout=90)


def report(name, ok, detail=""):
    print(f"{'AGREE' if ok else 'DISAGREE'} {name}")
    if not ok and detail:
        print(f"  {detail}")
    return ok


def main():
    if len(sys.argv) != 2 or sys.argv[1] != "check":
        print("usage: python3 mind.py check")
        return 2
    results = []

    want = '{"model":"local","messages":[{"role":"user","content":"Say \\"hi\\" \\\\ now"}],"temperature":0}'
    results.append(report("request builder corpus", build_request('Say "hi" \\ now') == want,
                          build_request('Say "hi" \\ now')))

    fixtures = json.load(open(os.path.join(HERE, "fixtures", "mock-chat.json")))
    body = fixtures["routes"][0]["body"].encode()
    content = json.loads(body)["choices"][0]["message"]["content"]
    prompt_bytes = os.path.getsize(os.path.join(HERE, "fixtures", "prompt.txt"))

    server = subprocess.Popen([MOCK, os.path.join(HERE, "fixtures", "mock-chat.json"), str(PORT)],
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        line = server.stdout.readline().strip()
        assert line == f"MOCK listening on 127.0.0.1:{PORT} fixtures=1", line
        time.sleep(0.2)
        proc = run_mind(["fixtures/policy-lab.txt", ENDPOINT, "fixtures/prompt.txt"])
        head = (f"MIND status=200 prompt_bytes={prompt_bytes} reply_bytes={len(body)} "
                f"fnv1a64={fnv1a64(body)} endpoint={ENDPOINT}\n")
        results.append(report("mock completion", proc.stdout == head + content + "\n" and proc.returncode == 0,
                              f"exit={proc.returncode} stdout={proc.stdout!r}"))
        proc = run_mind(["fixtures/policy-deny.txt", ENDPOINT, "fixtures/prompt.txt"])
        results.append(report("deny before wire", proc.stdout == f"DENY rule=cleartext_http url={ENDPOINT}\n"
                              and proc.returncode == 1, f"exit={proc.returncode} stdout={proc.stdout!r}"))
    finally:
        server.kill()

    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write("x" * 5000)
        big = f.name
    try:
        proc = run_mind(["fixtures/policy-lab.txt", ENDPOINT, big])
        results.append(report("prompt bound fence", proc.stdout == "MIND_ERROR prompt_too_large limit=4096 bytes=5000\n"
                              and proc.returncode == 2, f"exit={proc.returncode} stdout={proc.stdout!r}"))
    finally:
        os.unlink(big)

    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
