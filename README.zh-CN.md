# Codex Toolkit

[![Agensi 免费技能包](https://img.shields.io/badge/Agensi-Free%20skill%20pack-2563eb)](https://www.agensi.io/skills/codex-toolkit-for-code-review-debugging-and-tests)

用 [Codex](https://developers.openai.com/codex/) 审查代码并标出文件和行号、复现 Bug，或为边界情况编写测试。项目采用 MIT 许可证，包含三个技能和一个可选的 Python 命令行工具，用于检查开发环境和技能文件。

**试试找出这一行里的 Bug。** 把 `a / b` 改成 `a // b`，用 `6 / 3` 测试依然会通过。哪个用例能发现问题？[运行四个测试](docs/division-example.md) 或 [在 Agensi 免费试用技能包](https://www.agensi.io/skills/codex-toolkit-for-code-review-debugging-and-tests)。

> 🇬🇧 English version: [README.md](README.md)

## v0.2.0 包含什么

| 部分 | 作用 |
| --- | --- |
| **Toolkit CLI（`ctk`）** | `ctk doctor` 检查开发环境（Python、Git、Codex 登录状态等）；`ctk skills list` / `ctk skills validate` 管理 Skills。 |
| **Toolkit Skills** | 三个可复用的 Codex Skill：`code-review`（代码审查）、`bug-investigator`（Bug 排查）、`test-generator`（测试生成）。 [在 Agensi 免费使用这三个技能](https://www.agensi.io/skills/codex-toolkit-for-code-review-debugging-and-tests) |
| **Skill Test Lab（离线预览）** | 校验三个技能与同名案例的配对、标题和内容。 |

本版只检查文件结构，不执行提示词或对模型回答打分。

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
ctk lab check --root .
```

以上 Bash 命令需要 Python 3.9+ 和 Git。安装时会自动安装 PyYAML。
使用发行版里的 wheel 时，请另外下载同一版本的源码以获取技能文件。

## 从 v0.1.1 升级

YAML 文件头的两条 `---` 分隔线必须从行首开始。多行描述中缩进的 `---`
会保留为正文。无效日期会导致该技能校验失败，其他技能将继续校验。
请在仓库根目录运行案例检查，或通过 `--root` 指定仓库目录。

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
ctk lab check --root .
```

在仓库根目录执行。CI 还会严格校验内置技能，并在隔离环境中安装并验证 wheel。

## 离线检查技能和案例

在仓库根目录运行 `ctk lab check --root .`。每个可见技能都需要同名的 Markdown
案例，且 Input 和 Expected behavior 两节都要有内容。检查在本地完成，不会给回答打分。
运行 `ctk doctor --json`、`ctk skills validate --strict --json` 或
`ctk lab check --root . --json` 可获取机器可读的结果。

## 路线图

- **v0.2.0（本版本）** 提供 JSON 摘要和离线案例结构校验。回答质量评审仍需人工完成。
- **v0.3.0：** 社区建设——开放 Issue 和 PR、贡献指南、社区提交的 Skill、
  GitHub Releases。
- **v0.4.0：** 生态扩展——支持更多语言、可选 MCP 集成、插件化分发、
  Skill 质量排行榜。

## 参与贡献

欢迎贡献，哪怕只提交一个 Skill 也可以。见
[CONTRIBUTING.md](CONTRIBUTING.md) 和[行为准则](CODE_OF_CONDUCT.md)。

## 许可证

MIT——见 [LICENSE](LICENSE)。
