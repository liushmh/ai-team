# AI Team Shared Context System — Claude Code 配置

> Claude Code 每次 session 启动自动读取此文件。

---

## ⚡ Session 启动清单（每次必读）

1. `CC_Doc/memory/project-brain.md` — 业务规则 + 架构约定 + 已知问题
2. `CC_Doc/memory/session-log.md`   — 最近动态 + 上次 session 留在哪里
3. `CC_Doc/tasks/sprint-1-issues.md` — Sprint 1 任务列表

---

## 📋 项目信息

- **Project**: `AI Team Shared Context System`
- **Repo**: `liushmh/ai-team`
- **Stack**: `Python 3.11 + Click CLI + Pydantic v2 + ChromaDB + GitHub Actions`
- **Package name**: `ai-team`
- **Entry point**: `ai-team` CLI (`src/ai_team/cli.py`)

---

## 🤖 完整 Agent 团队

| Wave | Agent | 文件 | 触发场景 |
|------|-------|------|---------|
| 1 | 👩‍💼 Product Manager | `CC_Doc/agents/product-manager.md` | 需求分析、feature 讨论、sprint scope |
| 1 | 🏗️ Architect | `CC_Doc/agents/architect.md` | 架构决策、代码审查、冲突分析、ADR |
| 1 | 📋 Project Manager | `CC_Doc/agents/project-manager.md` | sprint 规划、issue 管理、进度跟踪 |
| 2 | ⚙️ Backend Dev | `CC_Doc/agents/backend-dev.md` | CLI 开发、loader/registry/memory/skills/access 实现 |
| 2 | 🤖 AI Dev | `CC_Doc/agents/ai-dev.md` | ChromaDB、embeddings、vector search、log ingestion |
| 2 | 🧪 QA Engineer | `CC_Doc/agents/qa-engineer.md` | 写测试、业务规则验证、性能 benchmark |
| 2 | 🚀 Ops Dev | `CC_Doc/agents/ops-dev.md` | pyproject.toml、CI/CD、PyPI release、scripts |

---

## 🎯 Skill 触发词

| 说... | Skill |
|-------|-------|
| `daily task` / `今日任务` | daily-task |
| `solve #X` / `fix issue` | issue-solver |
| `review PR #X` | pr-review |
| `sprint retro` | sprint-retro |
| `deploy` / `上线` / `release` | release-deploy |
| `wrap up` / `收工` | session-wrap |

---

## 📏 编码规范

### 必须遵守

- **Schema 验证**: 所有文件读取通过 Pydantic 模型 (`schema.py`)，不得直接访问 raw dict
- **原子写入**: 写文件必须先写 `.tmp`，再 `os.rename()`，不得直接写目标文件
- **Memory 只追加**: `memory.add()` 写新文件；`memory.archive()` 设置 `archived: true`；`memory.delete()` 不存在
- **路径解析**: 始终用 `find_repo_root()` + 相对路径，不得硬编码路径
- **异常类型化**: 抛出 `ContextLoadError` / `PermissionDeniedError` / `SchemaValidationError`，不得静默吞掉异常
- **CLI 输出**: 错误信息输出到 stderr + exit 1；支持 `--json` flag

### 禁止

- ❌ `open()` 后不做 Pydantic 验证
- ❌ 硬编码路径如 `Path("ai/agents/")`
- ❌ 在 `vector.py` 之外直接调用 ChromaDB
- ❌ 在 `loader.py` 里发起网络请求（必须离线可用）
- ❌ `memory.delete()` — 用 `memory.archive()` 代替
- ❌ 模块级可变全局变量

---

## 🗂️ 文档导航

```
CC_Doc/memory/project-brain.md    ← START HERE every session
CC_Doc/memory/session-log.md      ← 最近动态
CC_Doc/memory/decisions.md        ← 决策日志 (ADRs)
CC_Doc/agents/                    ← 全部 agent profiles (source of truth)
.claude/agents/                   ← synced copy (run scripts/sync-agents.sh to update)
CC_Doc/prods/requirements.md      ← 产品需求 + 业务规则
CC_Doc/prods/architecture.md      ← 系统架构 + 代码约定
CC_Doc/tasks/sprint-plan.md       ← Sprint 计划（3 sprints）
CC_Doc/tasks/sprint-1-issues.md   ← Sprint 1 issue 列表（8 issues）
CC_Doc/tasks/issue-template.md    ← GitHub issue 模板
```

---

## 🔧 常用命令

```bash
# 开发环境
uv sync --dev           # 安装所有依赖
pip install -e ".[dev]" # 或用 pip

# 运行测试
pytest tests/unit/
pytest tests/ --cov=ai_team

# 代码检查
ruff check src/

# Sync agents
./scripts/sync-agents.sh

# 使用 ai-team CLI（安装后）
ai-team init            # 初始化 ai/ 目录
ai-team load            # 加载全量 context（输出 JSON）
ai-team agent add ...   # 注册 agent
ai-team memory add ...  # 写入 memory
ai-team memory list     # 列出 memory 条目
ai-team search "..."    # 语义搜索（Sprint 2）
```
