# Codex Toolkit

一个为 [Codex](https://developers.openai.com/codex/) 开发者打造的开源效率工具箱。

**核心理念：** 让 Codex 更可靠、更高效、更容易使用，让开发者不必每次都
从零开始配置自己的 AI 开发环境。

> 🇬🇧 English version: [README.md](README.md)

## v0.1.1 包含什么

| 部分 | 作用 |
| --- | --- |
| **Toolkit CLI（`ctk`）** | `ctk doctor` 检查开发环境（Python、Git、Codex 登录状态等）；`ctk skills list` / `ctk skills validate` 管理 Skills。 |
| **Toolkit Skills** | 三个可复用的 Codex Skill：`code-review`（代码审查）、`bug-investigator`（Bug 排查）、`test-generator`（测试生成）。 |
| **Skill Test Lab（轻量版）** | 每个 Skill 一个测试用例（`skill-tests/cases/`），以及一份真实跑出来的校验报告（`skill-tests/reports/`）。 |

路线图里的第 2–4 阶段（完整 Skill Test Lab、社区建设、生态扩展）**还不
在这个版本里**，见下方[路线图](#路线图)。

## 快速上手

```bash
git clone https://github.com/CyrusFu7/codex-toolkit.git
cd codex-toolkit
python -m venv .venv
source .venv/bin/activate
python -m pip install -e packages/cli
ctk --version
ctk skills list --skills-dir skills
ctk skills validate --skills-dir skills --strict
```

以上 Bash 命令需要 Python 3.9+ 和 Git。安装时会自动安装 PyYAML。
使用发行版里的 wheel 时，请另外下载同一版本的源码以获取技能文件。

## 从 v0.1.0 升级

显式指定的技能路径按当前工作目录解析。路径不存在、指向普通文件或无法读取时，
`skills list` 和 `skills validate` 都会返回 `1`。在 `packages/cli` 下运行时，
可省略 `--skills-dir` 自动向上查找，或传入 `--skills-dir ../../skills`。
真实空目录默认校验通过，加上 `--strict` 则返回 `1`。详见[变更记录](CHANGELOG.md)。

## 环境检查

`ctk doctor` 调用 `codex login status` 检查登录状态。缺少 Codex CLI 会报错。
未登录或缺少 Node.js 时会发出警告。API 密钥的值不会显示。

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
python -m pip install -e 'packages/cli[dev]'
python -m pytest packages/cli/tests -q
ctk skills validate --skills-dir skills --strict
```

在仓库根目录执行。CI 还会严格校验内置技能，并在隔离环境中安装并验证 wheel。

## 离线检查技能和案例

在仓库根目录运行 `ctk lab check --root .`。每个可见技能都需要同名的 Markdown
案例，且 Input 和 Expected behavior 两节都要有内容。检查在本地完成，不会给回答打分。
运行 `ctk doctor --json`、`ctk skills validate --strict --json` 或
`ctk lab check --root . --json` 可获取机器可读的结果。

## 路线图

- **v0.1.1（本版本）：** CLI 基础功能（`doctor`、`skills list`、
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
