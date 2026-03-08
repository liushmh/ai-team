
多个 AI agents 在同一个团队项目中，能够共享 skills / memory / design / logs / decisions，并在项目启动时自动同步。

文档保持在 架构层面 + 产品需求层面，不进入实现细节。

⸻

AI Team Shared Context System

High-Level Requirements Document

1. Background

随着 AI Coding（Claude / Cursor / Copilot / Agents）的普及，一个团队往往同时使用多个 AI Agents 参与开发，例如：
	•	Architect Agent
	•	Coding Agent
	•	Test Agent
	•	DevOps Agent
	•	Monitoring Agent

这些 agents 需要共享：
	•	项目需求
	•	系统架构
	•	API 设计
	•	数据库设计
	•	技术决策
	•	运行日志
	•	生产事故
	•	Agent memory

目前这些信息通常分散在：
	•	Git docs
	•	Wiki
	•	Slack
	•	logs
	•	prompts

导致 AI agents 无法持续共享上下文，每次会话都需要重新提供 context。

因此需要构建一个 Team AI Context System。

⸻

2. Objectives

系统目标：
	1.	统一 AI 项目知识库
	2.	支持多 Agent 共享上下文
	3.	支持 Agent Memory 持久化
	4.	支持 Git 同步
	5.	支持 AI 启动自动加载 context
	6.	支持团队协作

核心原则：

AI agents should share the same project brain.


⸻

3. Scope

系统主要管理以下信息：

Project Knowledge
	•	requirements
	•	architecture
	•	API design
	•	database schema
	•	coding standards

Agent Definitions
	•	agent roles
	•	agent prompts
	•	agent skills

Agent Memory
	•	decisions
	•	previous solutions
	•	incidents
	•	learned patterns

Observability
	•	important logs
	•	production incidents
	•	performance issues

⸻

4. Key Capabilities

4.1 Shared AI Project Context

系统需要提供统一的 Project Context Repository。

包含：

requirements
architecture
api design
database schema
tech stack
coding standards

AI agents 启动时自动加载。

⸻

4.2 Agent Registry

系统需要支持 Agent Registry。

记录：

Agent Name
Role
Skills
Prompt
Memory scope

例如：

Agent	Role
Architect	System design
Builder	Code generation
QA	Test generation
Ops	Observability


⸻

4.3 Skills Library

系统需要支持 Agent Skills 管理。

Skill 定义：

skill name
description
input schema
output schema

例如：

Generate DB schema
Generate API spec
Analyze logs
Generate test cases

Skills 可以被多个 agents 使用。

⸻

4.4 Agent Memory System

系统需要支持 Persistent Agent Memory。

Memory 类型：

Short-Term Memory

当前任务 context。

例如：

current task
recent decisions
recent code changes


⸻

Long-Term Memory

项目经验。

例如：

architecture decisions
known bugs
performance lessons
production incidents


⸻

Agent-specific Memory

每个 agent 的学习记录：

builder learned patterns
qa test coverage notes
ops monitoring rules


⸻

5. Context Loading

系统需要支持 AI 启动自动加载 context。

启动流程：

Agent start
      ↓
Load project context
      ↓
Load agent definition
      ↓
Load skills
      ↓
Load memory

context 来源：

git repo
vector database
memory storage


⸻

6. Git Integration

系统需要支持 Git-based synchronization。

所有 AI context 文件存储在：

repo/ai/

例如：

ai/
   requirements.md
   architecture.md
   agents.md
   skills.md
   monitoring.md
   memory/

团队流程：

git pull
AI load context
start agents


⸻

7. Observability Integration

系统需要支持 AI-aware Observability。

记录：

critical logs
system incidents
performance problems
root cause analysis

这些信息会进入 AI memory。

例如：

incident_2026_02_10.md


⸻

8. Multi-Agent Collaboration

系统需要支持 Agent collaboration。

例如：

Architect → design system
Builder → implement code
QA → generate tests
Ops → analyze logs

所有 agents 共享：

project context
memory
skills


⸻

9. Data Storage

系统需要支持三种存储：

Structured Data

YAML
JSON
Markdown

存储：
	•	requirements
	•	architecture
	•	agent definitions

⸻

Vector Storage

用于：

semantic search
memory retrieval
context retrieval

例如：

architecture decisions
past incidents
lessons learned


⸻

Git Repository

作为 source of truth。

⸻

10. Security and Access Control

系统需要支持：

team-level access control
agent-level permissions
memory scope control

例如：

builder agent cannot modify architecture docs
qa agent cannot modify production configs


⸻

11. Non-Functional Requirements

Performance

context loading < 2 seconds

⸻

Scalability

支持：

10+ agents
100k memory entries


⸻

Reliability

context 不可丢失。

⸻

12. Example Use Case

开发团队启动项目：

git clone repo
start AI agents

系统自动：

load requirements
load architecture
load agents
load skills
load memory

然后 agents 开始协作。

⸻

13. Future Extensions

未来可能扩展：

Knowledge Graph

architecture graph
dependency graph
decision graph


⸻

Incident Learning

AI 自动分析：

logs
incidents
root causes


⸻

Agent Self-Improvement

agents 更新自己的 memory。

⸻

14. Success Criteria

系统成功的标志：
	1.	新 agent 启动 无需手动输入项目 context
	2.	agents 可以 共享项目经验
	3.	团队 AI 协作效率提升
	4.	项目知识不会随着人员流失而丢失
