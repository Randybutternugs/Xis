"""Build a deployable app.yaml from app.yaml.example and the LIVE env variables.

    python scripts/build_app_yaml.py app.yaml.example app.yaml

For a machine without app.yaml (it is gitignored). Copies the example verbatim
except the env_variables block, which becomes every variable of the version
currently serving traffic. Prints only the version id and key names, never a
value. Deploy with `gcloud app deploy app.yaml`, then delete app.yaml.
"""

import json
import os
import re
import shutil
import subprocess
import sys

# Stripe is not configured in production, so these hold placeholders on the
# live version too. A placeholder anywhere else means a real secret is missing.
STRIPE_UNSET = {"HP_PRICE_ID", "STRIPE_PUBLISHABLE_KEY", "STRIPE_SECRET_KEY", "STRIPE_WEBHOOK_SECRET"}


def render(example_text, env):
    """The example text with its env_variables block replaced by `env`."""
    lines = example_text.splitlines(keepends=True)
    start = next(i for i, line in enumerate(lines) if line.startswith("env_variables:"))
    end = start + 1
    while end < len(lines) and (not lines[end].strip() or lines[end][0] in " \t"):
        end += 1
    block = ["env_variables:\n"] + [f"  {k}: {json.dumps(v)}\n" for k, v in sorted(env.items())] + ["\n"]
    return "".join(lines[:start] + block + lines[end:])


def check(env):
    """Exit if any variable other than the unset Stripe ones is a placeholder."""
    bad = sorted(k for k, v in env.items() if "REPLACE_WITH" in str(v) and k not in STRIPE_UNSET)
    if bad:
        sys.exit(f"placeholder values in live env for: {bad}")


def _gcloud(*args):
    # No --filter expressions: on Windows gcloud is a .cmd and cmd.exe reads '>' as a redirect.
    exe = shutil.which("gcloud") or shutil.which("gcloud.cmd")
    return subprocess.run([exe, *args], capture_output=True, text=True, check=True).stdout


def live_env():
    """(serving version id, its envVariables)."""
    versions = json.loads(_gcloud("app", "versions", "list", "--service", "default", "--format=json"))
    ids = [v["id"] for v in versions if float(v.get("traffic_split") or 0) > 0]
    if len(ids) != 1:
        sys.exit(f"expected one serving version, got {ids}")
    described = json.loads(_gcloud("app", "versions", "describe", ids[0], "--service", "default", "--format=json"))
    return ids[0], described["envVariables"]


def main(argv):
    example, out = argv[1], argv[2]
    if os.path.exists(out):
        sys.exit(f"{out} already exists; move it aside first")
    version, env = live_env()
    check(env)
    with open(example, encoding="utf-8") as f:
        text = render(f.read(), env)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"version {version}: wrote {len(env)} keys to {out}")
    print(", ".join(sorted(env)))


if __name__ == "__main__":
    main(sys.argv)
