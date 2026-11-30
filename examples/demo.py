"""Run the integrated workspace on generated synthetic data: no data files and no API keys.

Usage (repository root):
  uv run --extra app --extra module2 --extra module4 python -m examples.demo [--port 8000]

Builds a synthetic data release in a temporary folder (examples/synthetic_release.py), starts a placeholder
language model on a loopback port (examples/llm_stub.py) and serves integrated_app.py on 127.0.0.1. Settings
from the shell (SHARED_DATA_*, MODULE4_*) are ignored so the demo always shows the same data. Ctrl+C stops
everything and removes the temporary folder.
"""

import argparse
import importlib.util
import os
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent

# Python packages the demo needs, by the uv extra that installs them.
REQUIRED = {"app": ("shiny", "plotly"), "module2": ("sklearn", "pyarrow")}
SYNC_HINT = "uv sync --frozen --extra app --extra module2 --extra module4"


def missing_dependencies():
    """The uv extras whose packages are not installed, e.g. ["module2"]."""
    return [extra for extra, names in REQUIRED.items() if not all(importlib.util.find_spec(n) for n in names)]


def require_dependencies():
    missing = missing_dependencies()
    if missing:
        print(f"Missing dependencies for the synthetic demo (extras: {', '.join(missing)}).\n"
              f"Install them with:  {SYNC_HINT}", file=sys.stderr)
        raise SystemExit(2)


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def port_free(port):
    with socket.socket() as s:
        try:
            s.bind(("127.0.0.1", port))
        except OSError:
            return False
        return True


def wait_http(url, process, seconds=90):
    for _ in range(int(seconds * 5)):
        if process.poll() is not None:
            raise RuntimeError(f"Process exited early ({process.returncode}) for {url}")
        try:
            urllib.request.urlopen(url, timeout=1)
            return
        except OSError:
            time.sleep(0.2)
    raise RuntimeError(f"No response from {url}")


def clean_env():
    """The shell environment without data-source and model settings."""
    drop = ("SHARED_DATA_", "MODULE2_", "MODULE4_", "APP_STATE_", "DATABASE_URL")
    return {k: v for k, v in os.environ.items() if not k.startswith(drop)}


def stub_env(release_dir, stub_port):
    """App settings for a release and the placeholder model."""
    return {**clean_env(), "SHARED_DATA_ARTIFACT_DIR": str(release_dir), "MODULE4_LLM_PROVIDER": "openai",
            "MODULE4_LLM_BASE_URL": f"http://127.0.0.1:{stub_port}", "MODULE4_LLM_MODEL": "deterministic-stub",
            "MODULE4_RAG_DENSE": "0"}


def stop(process):
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=15)
        except subprocess.TimeoutExpired:
            process.kill()


def _interrupt(signum, frame):
    raise KeyboardInterrupt


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--port", type=int, default=8000, help="App port on 127.0.0.1 (default 8000)")
    args = parser.parse_args(argv)
    require_dependencies()
    # Ctrl+C or a termination request stops the model stub and the app, then removes the temporary release.
    signal.signal(signal.SIGINT, _interrupt)
    signal.signal(signal.SIGTERM, _interrupt)
    if not port_free(args.port):
        parser.error(f"Port {args.port} is in use; choose another with --port")

    from examples.synthetic_release import build_demo_release

    with tempfile.TemporaryDirectory(prefix="marvel-demo-") as temp:
        print("Building the synthetic data release (about a minute)…", flush=True)
        release = build_demo_release(Path(temp) / "release")["model"]
        processes = []
        try:
            stub_port = free_port()
            stub = subprocess.Popen([sys.executable, str(HERE / "llm_stub.py"), str(stub_port)], cwd=ROOT,
                                    env=clean_env(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            processes.append(stub)
            wait_http(f"http://127.0.0.1:{stub_port}/v1/models", stub)
            app = subprocess.Popen([sys.executable, "-m", "shiny", "run", "integrated_app.py", "--host", "127.0.0.1",
                                    "--port", str(args.port)], cwd=ROOT, env=stub_env(release, stub_port))
            processes.append(app)
            url = f"http://127.0.0.1:{args.port}/"
            wait_http(url, app)
            print(f"\nSynthetic demo running at {url}  (placeholder language model). Ctrl+C stops it.", flush=True)
            app.wait()
        except KeyboardInterrupt:
            pass
        finally:
            for process in reversed(processes):
                stop(process)
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    raise SystemExit(main())
