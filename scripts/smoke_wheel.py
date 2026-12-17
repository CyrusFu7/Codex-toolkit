"""Build from source and exercise the installed wheel outside this checkout."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile


def main():
    root = Path(__file__).resolve().parents[1]
    package = root / "packages" / "cli"
    license_bytes = (root / "LICENSE").read_bytes()
    if (package / "LICENSE").read_bytes() != license_bytes:
        raise SystemExit("Sync packages/cli/LICENSE with LICENSE")

    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    with tempfile.TemporaryDirectory() as tmp:
        def run(*args):
            subprocess.run(args, cwd=tmp, env=env, check=True)

        run(sys.executable, "-m", "pip", "wheel", "--no-deps", "-w", tmp, package)
        wheel, = Path(tmp).glob("*.whl")
        with ZipFile(wheel) as archive:
            if not any(name.endswith(".dist-info/licenses/LICENSE")
                       for name in archive.namelist()):
                raise SystemExit("License missing from wheel")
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
        run(cli, "--version")
        run(cli, "skills", "validate", "--strict", "--skills-dir", root / "skills")
        run(cli, "skills", "list", "--skills-dir", root / "skills")


if __name__ == "__main__":
    main()
