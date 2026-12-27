import json
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]


def build(*arguments):
    env = os.environ.copy()
    env.pop("POS_GOOGLE_OAUTH_CLIENT_ID", None)
    env.pop("POS_API_EXECUTION_DEPLOYMENT_ID", None)
    return subprocess.run(
        [sys.executable, "scripts/build_github_pages.py", *arguments],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def read_built_config():
    contents = (ROOT / "site" / "config.js").read_text(encoding="utf-8")
    prefix = "window.BAKERY_POS_CONFIG = "
    return json.loads(contents.removeprefix(prefix).strip().rstrip(";"))


def test_local_demo_build_is_loopback_demo_only():
    result = build("--local-demo")

    assert result.returncode == 0, result.stderr
    page = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    config = read_built_config()
    assert config == {"oauthClientId": "", "apiDeploymentId": "", "localDemo": True}
    assert "LOCAL DEMO — sample data only" in page
    assert "https://accounts.google.com/gsi/client" not in page


def test_regular_build_does_not_include_local_demo():
    result = build()

    assert result.returncode == 0, result.stderr
    page = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    config = read_built_config()
    assert config["localDemo"] is False
    assert "LOCAL DEMO — sample data only" not in page
    assert "https://accounts.google.com/gsi/client" in page


def test_local_demo_and_required_production_config_are_mutually_exclusive():
    result = build("--local-demo", "--require-config")

    assert result.returncode != 0
    assert "not allowed with argument" in result.stderr
