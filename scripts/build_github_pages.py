import argparse
import json
import os
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "apps_script"
OUTPUT = ROOT / "site"


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the static Bakery POS GitHub Pages site.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--require-config", action="store_true")
    mode.add_argument("--local-demo", action="store_true")
    args = parser.parse_args()

    client_id = "" if args.local_demo else os.environ.get("POS_GOOGLE_OAUTH_CLIENT_ID", "").strip()
    deployment_id = "" if args.local_demo else os.environ.get("POS_API_EXECUTION_DEPLOYMENT_ID", "").strip()
    if args.require_config and (not client_id or not deployment_id):
        parser.error(
            "Set POS_GOOGLE_OAUTH_CLIENT_ID and POS_API_EXECUTION_DEPLOYMENT_ID before building."
        )

    page = (SOURCE / "index.html").read_text(encoding="utf-8")
    styles = (SOURCE / "Styles.html").read_text(encoding="utf-8")
    client = (SOURCE / "Client.html").read_text(encoding="utf-8")
    page = page.replace('<?!= include("Styles"); ?>', styles)
    if args.local_demo:
        local_demo = (SOURCE / "LocalDemo.html").read_text(encoding="utf-8")
        page = page.replace(
            '<?!= include("Client"); ?>',
            local_demo + "\n" + client,
        )
        page = page.replace(
            '    <script src="https://accounts.google.com/gsi/client" async defer></script>\n',
            "",
        )
    else:
        page = page.replace('<?!= include("Client"); ?>', client)
    if "<?!=" in page:
        raise SystemExit("Unresolved Apps Script template directive in GitHub Pages HTML.")

    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "index.html").write_text(page, encoding="utf-8")
    config = {
        "oauthClientId": client_id,
        "apiDeploymentId": deployment_id,
        "localDemo": args.local_demo,
    }
    (OUTPUT / "config.js").write_text(
        "window.BAKERY_POS_CONFIG = " + json.dumps(config, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )
    (OUTPUT / ".nojekyll").write_text("", encoding="utf-8")
    copy_static_files()


def copy_static_files() -> None:
    """Copies apps_script/web/ (app icons, manifest, product photos) into the site as-is."""
    web = SOURCE / "web"
    if not web.is_dir():
        return
    for path in web.rglob("*"):
        if not path.is_file() or path.suffix.lower() == ".md":
            continue
        target = OUTPUT / path.relative_to(web)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)


if __name__ == "__main__":
    main()
