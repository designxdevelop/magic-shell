#!/usr/bin/env python3
"""Benchmark the Blood Magic Shell against the legacy Bun/TypeScript build.

Usage:
  python3 benchmarks/bench.py [--iterations 25] [--e2e-iterations 15] [--json benchmarks/results.json]

The script extracts the last TypeScript/Bun release (commit bfdc935) into a temporary
directory, installs its pinned dependencies with Bun, and builds the legacy CLI there. It then
starts a local OpenAI-compatible stub, runs both CLIs against the same temporary HOME/config,
and reports median wall-clock time and speedup. No API keys are needed; the first run may need
network access if Bun's package cache is empty.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import platform
import shutil
import statistics
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BLOOD = ROOT / "dist" / "msh"
LEGACY_REF = "bfdc935"


class StubHandler(BaseHTTPRequestHandler):
    def do_POST(self):  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        self.rfile.read(length)
        body = json.dumps(
            {"choices": [{"message": {"role": "assistant", "content": "echo blood-bench"}}]}
        ).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def start_stub() -> tuple[HTTPServer, int]:
    server = HTTPServer(("127.0.0.1", 0), StubHandler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, port


def command_version(command: list[str], env: dict[str, str]) -> str:
    try:
        out = subprocess.run(command, env=env, capture_output=True, text=True, timeout=20)
        return (out.stdout or out.stderr).strip().splitlines()[0] if (out.stdout or out.stderr).strip() else ""
    except Exception:
        return ""


def measure(command: list[str], env: dict[str, str], iterations: int, warmup: int = 2) -> dict[str, float]:
    for _ in range(warmup):
        subprocess.run(command, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    samples: list[float] = []
    for _ in range(iterations):
        start = time.perf_counter()
        subprocess.run(command, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
        samples.append((time.perf_counter() - start) * 1000.0)
    ordered = sorted(samples)
    p95 = ordered[min(len(ordered) - 1, int(round(0.95 * (len(ordered) - 1))))]
    return {
        "medianMs": round(statistics.median(samples), 2),
        "meanMs": round(statistics.mean(samples), 2),
        "minMs": round(min(samples), 2),
        "p95Ms": round(p95, 2),
    }


def make_home(port: int) -> str:
    home = tempfile.mkdtemp(prefix="magic-shell-bench-")
    config_dir = Path(home) / ".magic-shell"
    config_dir.mkdir(parents=True)
    config = {
        "provider": "custom",
        "openrouterApiKey": "",
        "opencodeZenApiKey": "",
        "cloudflareAccountId": "",
        "cloudflareAiGatewayId": "default",
        "defaultModel": "bench",
        "thinkingLevel": "low",
        "safetyLevel": "moderate",
        "dryRunByDefault": False,
        "blockedCommands": [":(){ :|:& };:", "> /dev/sda", "mkfs", "dd if=/dev/zero", "chmod -R 777 /", "chown -R"],
        "confirmedDangerousPatterns": [],
        "repoContext": False,
        "checkForUpdates": True,
        "autoUpdate": False,
        "theme": "opencode",
        "customModels": [
            {
                "id": "bench",
                "name": "Bench",
                "description": "Local stub",
                "modelId": "stub",
                "baseUrl": f"http://127.0.0.1:{port}/v1",
                "contextLength": 8192,
                "category": "smart",
            }
        ],
    }
    (config_dir / "config.json").write_text(json.dumps(config, indent=2))
    return home


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--iterations", type=int, default=25)
    parser.add_argument("--e2e-iterations", type=int, default=15)
    parser.add_argument("--json", default=str(ROOT / "benchmarks" / "results.json"))
    args = parser.parse_args()

    if not BLOOD.exists():
        print("dist/msh is missing; run `make build` first.", file=sys.stderr)
        return 1
    bun = shutil.which("bun")
    if not bun:
        print("bun is missing; the legacy comparison needs Bun.", file=sys.stderr)
        return 1

    tmp = Path(tempfile.mkdtemp(prefix="magic-shell-old-"))
    old_bundle = tmp / "index.js"
    archive = subprocess.run(
        ["git", "-C", str(ROOT), "archive", "--format=tar", LEGACY_REF, "--", "package.json", "bun.lock", "tsconfig.json", "src"],
        capture_output=True,
    )
    if archive.returncode != 0:
        print(f"Could not read the TypeScript release from git commit {LEGACY_REF}; use a full clone.", file=sys.stderr)
        return 1
    with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as tar:
        tar.extractall(tmp, filter="data")
    subprocess.run(
        [bun, "install", "--frozen-lockfile", "--production", "--ignore-scripts"],
        cwd=tmp, check=True, stdout=subprocess.DEVNULL,
    )
    subprocess.run(
        [bun, "build", str(tmp / "src" / "index.ts"), "--target", "bun", "--outfile", str(old_bundle)],
        cwd=tmp, check=True, stdout=subprocess.DEVNULL,
    )
    old_cmd = [bun, str(old_bundle)]
    new_cmd = [str(BLOOD)]

    server, port = start_stub()
    home = make_home(port)
    env = os.environ.copy()
    env["HOME"] = home
    env["SHELL"] = "/bin/zsh"
    env["NO_COLOR"] = "1"

    try:
        startup_cases = [
            ("version", "msh --version", ["--version"]),
            ("help", "msh --help", ["--help"]),
            ("themes", "msh --themes", ["--themes"]),
            ("models", "msh --models (176 models)", ["--models"]),
        ]
        end_to_end_cases = [
            ("translate", "msh \"list files\" (local model)", ["list files"]),
            ("dry-run", "msh -n \"list files\" (safety analysis)", ["-n", "list files"]),
            ("execute", "msh -x \"list files\" (translate + run)", ["-x", "list files"]),
        ]

        rows = []
        for key, label, argv in startup_cases:
            old = measure(old_cmd + argv, env, args.iterations)
            new = measure(new_cmd + argv, env, args.iterations)
            rows.append({"id": key, "group": "startup", "label": label, "old": old, "new": new,
                         "speedup": round(old["medianMs"] / new["medianMs"], 2)})
        for key, label, argv in end_to_end_cases:
            old = measure(old_cmd + argv, env, args.e2e_iterations)
            new = measure(new_cmd + argv, env, args.e2e_iterations)
            rows.append({"id": key, "group": "e2e", "label": label, "old": old, "new": new,
                         "speedup": round(old["medianMs"] / new["medianMs"], 2)})

        result = {
            "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "platform": f"{platform.system()} {platform.release()} {platform.machine()}",
            "bloodVersion": command_version(["blood", "--version"], env),
            "bunVersion": f"bun {command_version([bun, "--version"], env)}",
            "iterations": {"startup": args.iterations, "endToEnd": args.e2e_iterations},
            "artifactBytes": {"bloodCli": BLOOD.stat().st_size, "legacyCliBundle": old_bundle.stat().st_size},
            "rows": rows,
        }
        output = Path(args.json)
        output.write_text(json.dumps(result, indent=2) + "\n")
        print(f"wrote {output}")
        print(f"artifact: Blood CLI {result['artifactBytes']['bloodCli'] / 1024:.0f} KB vs legacy bundle {result['artifactBytes']['legacyCliBundle'] / 1024:.0f} KB")
        for row in rows:
            print(f"{row['label']}: old {row['old']['medianMs']} ms, Blood {row['new']['medianMs']} ms, {row['speedup']}x")
    finally:
        server.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.rmtree(home, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
