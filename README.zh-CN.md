# Codex Toolkit

一个为 [Codex](https://developers.openai.com/codex/) 开发者打造的开源效率工具箱。

**核心理念：** 让 Codex 更可靠、更高效、更容易使用，让开发者不必每次都
从零开始配置自己的 AI 开发环境。

> 🇬🇧 English version: [README.md](README.md)

## v0.1.0 包含什么

| 部分 | 作用 |
| --- | --- |
| **Toolkit CLI（`ctk`）** | `ctk doctor` 检查开发环境（Python、git、node、Codex CLI、API Key）；`ctk skills list` / `ctk skills validate` 管理 Skills。 |
| **Toolkit Skills** | 三个可复用的 Codex Skill：`code-review`（代码审查）、`bug-investigator`（Bug 排查）、`test-generator`（测试生成）。 |
| **Skill Test Lab（轻量版）** | 每个 Skill 一个测试用例（`skill-tests/cases/`），以及一份真实跑出来的校验报告（`skill-tests/reports/`）。 |

路线图里的第 2–4 阶段（完整 Skill Test Lab、社区建设、生态扩展）**还不
在这个版本里**，见下方[路线图](#路线图)。

## 快速上手

```bash
git clone https://github.com/CyrusFu7/codex-toolkit.git
cd codex-toolkit
pip install -e packages/cli
ctk doctor
```

需要 Python 3.9+ 和 `git`。CLI 只用 Python 标准库，没有任何第三方依赖。

## 示例：`ctk doctor`

下面是 2026-12-15 在一台 Linux 机器上真实跑出来的输出（ctk 0.1.0）。
两处 `FAIL` 在新机器上是正常的：当时没有设置 `OPENAI_API_KEY`，而且
Codex 还没运行过，所以没有 `~/.codex` 目录。

```text
Codex Toolkit doctor — environment report

[PASS] python: Python 3.12.3 (>= 3.9)
[PASS] git: found at /usr/bin/git
[PASS] node: found at /usr/bin/node
[PASS] codex: found at /opt/hatch-image/bin/codex
[FAIL] OPENAI_API_KEY: OPENAI_API_KEY is not set
[FAIL] ~/.codex: no config dir at /home/hatch/.codex (run `codex` once)

4/6 checks passed
Some checks failed — see FAIL lines above.
```

`ctk` 只会报告 `OPENAI_API_KEY` 是否设置了，绝不会打印密钥本身。

## 示例：`ctk skills validate`

```text
Codex Toolkit — skill validation report

[PASS] bug-investigator (skills/bug-investigator)
[PASS] code-review (skills/code-review)
[PASS] test-generator (skills/test-generator)

3/3 skills passed
```

## Skills

| Skill | 什么时候用 |
| --- | --- |
| `code-review` | 合并前想让别人再看一眼 diff 或 PR。 |
| `bug-investigator` | 出 Bug 了，需要找到真正的原因，而不是猜。 |
| `test-generator` | 新代码没有测试，或者想把边界情况也覆盖到。 |

每个 Skill 都遵循 Codex 的标准格式：`SKILL.md` 开头有 YAML frontmatter
（`name`、`description`），正文有具体的工作流程和诚实的适用范围说明。
详见 [docs/getting-started.md](docs/getting-started.md)。

## 测试

```bash
cd packages/cli
python -m pytest -q
```

v0.1.0 自带 14 个测试，在开发机上全部通过（`14 passed in 0.05s`，
pytest 9.2.0，Python 3.12.3）。

CI 会在每次 push 和 pull request 时跑同样的测试，外加 `ctk skills validate`
（`.github/workflows/ci.yml`）。

## 路线图

- **v0.1.0（本版本）：** CLI 基础功能（`doctor`、`skills list`、
  `skills validate`）、3 个高质量 Skill、基础测试。
- **v0.2.0：** Skill Test Lab——格式校验、自动化测试、质量评分和诊断报告。
- **v0.3.0：** 社区建设——开放 Issue 和 PR、贡献指南、社区提交的 Skill、
  GitHub Releases。
- **v0.4.0：** 生态扩展——支持更多语言、可选 MCP 集成、插件化分发、
  Skill 质量排行榜。

## 参与贡献

欢迎贡献，哪怕只提交一个 Skill 也可以。见
[CONTRIBUTING.md](CONTRIBUTING.md) 和[行为准则](CODE_OF_CONDUCT.md)。

## 许可证

MIT——见 [LICENSE](LICENSE)。
