"""Build from source and exercise the installed wheel outside this checkout."""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wheel", type=Path, help="Verify an existing local wheel")
    parser.add_argument("--tag", help="Require a release tag matching the installed CLI")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    package = root / "packages" / "cli"
    license_bytes = (root / "LICENSE").read_bytes()
    if (package / "LICENSE").read_bytes() != license_bytes:
        raise SystemExit("Sync packages/cli/LICENSE with LICENSE")

    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    with tempfile.TemporaryDirectory() as tmp:
        def run(*args, capture=False):
            return subprocess.run(args, cwd=tmp, env=env, check=True, stdout=subprocess.PIPE if capture else None)

        if args.wheel:
            wheel = args.wheel.resolve()
        else:
            run(sys.executable, "-m", "pip", "wheel", "--no-deps", "-w", tmp, package)
            wheel, = Path(tmp).glob("*.whl")
        with ZipFile(wheel) as archive:
            license_path, = [name for name in archive.namelist()
                             if name.endswith(".dist-info/licenses/LICENSE")]
            if archive.read(license_path) != license_bytes:
                raise SystemExit("Wheel license differs from LICENSE")
            for source in (package / "src/ctk").glob("*.py"):
                if archive.read("ctk/" + source.name) != source.read_bytes():
                    raise SystemExit(f"Wheel differs from {source.name}")
        venv = Path(tmp) / "consumer"
        # Use the outer pip (>=22.3) even when the OS omits ensurepip.
        run(sys.executable, "-m", "venv", "--without-pip", venv)
        scripts = venv / ("Scripts" if os.name == "nt" else "bin")
        python = scripts / ("python.exe" if os.name == "nt" else "python")
        cli = scripts / ("ctk.exe" if os.name == "nt" else "ctk")
        pip = [sys.executable, "-m", "pip", "--python", python]
        run(*pip, "install", wheel)
        run(*pip, "check")
        run(python, "-c", "from importlib.metadata import version; import ctk; "
            "raise SystemExit(int(version('codex-toolkit-cli') != ctk.__version__))")
        version = run(cli, "--version", capture=True).stdout.decode().strip()
        if args.tag and args.tag != "v" + version.removeprefix("ctk "):
            raise SystemExit(f"{args.tag} does not match {version}")
        print(f"Verified {version} in a clean environment")
        run(cli, "skills", "validate", "--strict", "--skills-dir", root / "skills")
        run(cli, "skills", "list", "--skills-dir", root / "skills")
        result = run(cli, "lab", "check", "--root", root, "--json", capture=True)
        report = json.loads(result.stdout)
        if report["command"] != "lab check" or report["exit_code"] or not report["items"]:
            raise SystemExit("Unexpected lab report from installed wheel")
        print(f"Verified {report['summary']['passed']} offline case pairs")


if __name__ == "__main__":
    main()
