---
name: init-project
description: "Initialize any working directory into a standardized project structure with three stages: understand the project and generate/enrich agents.md, scaffold the directory skeleton, then classify and organize all raw materials into raw/ using a three-tier strategy. Use when the user asks to initialize a project, organize a workspace, set up a project directory, or mentions init project."
---

# Init Project

## Iron Rule: Always Ask and Always Report

- **Every stage MUST interact with the user.** Never run through stages silently.
- After completing each stage, pause and report what was done before starting the next stage.
- Use `request_user_input` to ask questions. Ask ONE question at a time. Do not batch unrelated questions.

## Workflow

### Stage 1: Understand and Write agents.md

**Step 1.1 — Survey the project**

Traverse the working directory. Report a brief summary: number of files, top-level folders, dominant file types, any existing README or documentation files found.

**Step 1.2 — Ask mandatory questions (one at a time)**

Ask these 4 questions in order using `request_user_input`. Do not skip any. Wait for each answer before asking the next.

| # | Question | Options |
|---|---|---|
| 1 | 这个项目的背景是什么？因何而启动、面向谁？ | Free text (Other) |
| 2 | 这个项目的最终目标是什么？需要产出哪些交付物？ | Free text (Other) |
| 3 | 项目有哪些关键约束或规则？（格式要求、命名规范、截止日期、特殊限制等） | Free text (Other) |
| 4 | 最终交付物以什么形式呈现？ | 演示文稿(PPT) / Word文档(DOCX) / 网页(HTML) / PDF / 综合多种 / Other |

**Step 1.3 — Handle existing agents.md**

- If `process/rules/agents.md` or `agents.md` already exists at project root: read it, compare against the four required sections below, identify what is missing or vague. Present findings to the user and ask whether to enrich the existing file or rewrite from scratch.
- If absent: generate from scratch.

**Step 1.4 — Write agents.md**

Write to `process/rules/agents.md` with these four sections:

- **项目背景**: Project origin, context, audience.
- **项目目标**: Final deliverables, success criteria.
- **目录结构**: The standardized directory layout with explanations of each folder's purpose:

  - `raw/` — 原始资料，只读不修改。`pics/` 图片、`docs/` 原始文档、`data/` 原始数据、`others/` 无法归类的文件。
  - `process/` — 服务于最终产物的过程性文件。`rules/` 项目规范和 agents.md、`scripts/` 辅助脚本、`tests/` 测试文件。所有中间产物（草稿、笔记、脚本、测试）都放这里。
  - `output/` — 最终交付物。子目录按应用场景命名（如 `ppt/`、`docx/`、`html/`）。
- **规则与约束**: Format requirements, naming conventions, notes.

**Stage 1 Complete - Report**: Tell the user agents.md has been written and summarize the project profile in 2-3 sentences. Ask if anything needs adjustment before proceeding.

### Stage 2: Scaffold Directory Skeleton

Create the following structure. If a directory already exists, skip it. Do NOT create output/ subdirectories yet.

```
{project_root}/
├── raw/
│   ├── pics/
│   ├── docs/
│   ├── data/
│   └── others/
├── process/
│   ├── rules/
│   ├── scripts/
│   └── tests/
└── output/
```

**Stage 2 Complete - Report**: Confirm which directories were created and which were skipped (already existed). Then suggest output/ subdirectories based on the project goal from agents.md — use `request_user_input` to let the user confirm. Common examples: `ppt/`, `docx/`, `html/`, `pdf/`, `img/`, `video/`. Create confirmed subdirectories, then report the final directory tree.

### Stage 3: Three-Tier Classification

Classify all files currently at the project root or loose in the project (not already inside raw/, process/, or output/).

Run `python {skill_path}/scripts/classify.py --root <project_root>` to get the classification plan in JSON.

**Review with user**: Present a summary (how many files go to each directory) using `request_user_input`. Let the user confirm before executing any moves.

After confirmation, move files according to the plan.

**Before Tier 1 — Identify process files**: Files that serve the final output but are not final deliverables themselves must go to `process/`, not `raw/`. Apply these rules first:

| Signal | Route to |
|---|---|
| Executable scripts (.py .sh .bat .ps1 .js .ts .rb .R) | `process/scripts/` |
| Filename contains test/spec/测试 | `process/tests/` |
| Filename contains draft/草稿/note/笔记/todo/tmp | `process/rules/` |
| Jupyter notebooks (.ipynb) | `process/scripts/` |
| Config/build files (.gitignore .env Makefile Dockerfile docker-compose.yml .editorconfig) that are project-level tooling | `process/rules/` |

After routing process files, classify the remaining files with the three tiers below. Files that are clearly original/raw materials go to `raw/`.

**Tier 1 - Extension and Filename Match**: Map by extension:

| Target | Extensions |
|---|---|
| raw/pics/ | .png .jpg .jpeg .gif .svg .bmp .webp .psd .ai .eps .ico .tiff .heic .raw |
| raw/docs/ | .pdf .docx .doc .pptx .ppt .xlsx .xls .txt .md .rtf .odt .pages |
| raw/data/ | .csv .json .xml .yaml .sql .db .sqlite .zip .rar .7z .tar .gz .xmind |

**Tier 2 - Content Preview**: For files unmatched by Tier 1, peek at file headers/magic bytes or first few lines to infer type, then classify accordingly.

**Tier 3 - Fallback**: Files still unclassified go to `raw/others/`.

**Stage 3 Complete - Report**: Output a final summary: how many files were moved to each directory, any files in others/, any skipped files and why.

## Rules

- Move files only; never copy or delete.
- On name collision, warn the user and skip (do not overwrite).
- Files >100MB: Tier 1 only, skip content preview.
- Skip symlinks/shortcuts; note them in the final report.
- Write agents.md in Chinese.
- ALWAYS interact with the user at each stage boundary. Never batch through silently.

## Resources

### scripts/classify.py

A Python script that scans the project root, classifies files by the three-tier rules above, and outputs a JSON plan. Review the plan with the user before executing.
