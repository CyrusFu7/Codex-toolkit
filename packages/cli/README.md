# Codex Toolkit CLI

Install this package in a virtual environment with Python 3.9 or later.
The `ctk` command checks the local development environment, validates skill
files and checks case structure offline. PyYAML is the only runtime dependency.

For the bundled skills and cases, download the matching repository source
from [GitHub Releases](https://github.com/CyrusFu7/Codex-toolkit/releases).
Run these commands from that checkout.

```bash
ctk --version
ctk skills validate --skills-dir skills --strict
ctk lab check --root . --json
```

Case checks do not execute prompts or score responses. See the project
[guide](https://github.com/CyrusFu7/Codex-toolkit/blob/main/docs/getting-started.md).
