# Init Project

一个用于项目初始化的 Codex skill：将任意工作目录整理为统一的 `raw / process / output` 三层结构，生成或完善 `agents.md`，并通过三级分类策略自动归档原始资料。

## 功能

- **三阶段工作流**：理解项目 → 搭建目录骨架 → 三级分类整理。
- **交互式执行**：每个阶段完成后暂停汇报，并通过 `request_user_input` 逐项提问确认。
- **agents.md 生成**：自动生成或增强项目规范文件，包含项目背景、目标、目录结构和规则约束。
- **自动分类脚本**：按扩展名、文件魔数、内容特征三级策略将散落文件归档。

## 目录结构

| 路径 | 说明 |
|---|---|
| `SKILL.md` | Skill 入口与完整工作流说明 |
| `agents/openai.yaml` | Skill 接口元数据（名称、简介） |
| `scripts/classify.py` | 三级文件分类脚本 |

## 使用方法

### 作为 Codex skill 使用

在 Codex 中触发初始化任务，例如：

- “初始化这个项目”
- “整理一下这个工作目录”
- “set up a project directory”

### 单独运行分类脚本

```powershell
python scripts/classify.py --root <项目根目录>
```

脚本会输出 JSON 分类计划，包含每个文件的归档去向和汇总统计，供确认后再移动文件。

## 生成的标准化结构

初始化后，目标项目会形成以下骨架：

```
{project_root}/
├── raw/              原始资料，只读不修改
│   ├── pics/         图片
│   ├── docs/         原始文档
│   ├── data/         原始数据
│   └── others/       无法归类的文件
├── process/          过程性文件
│   ├── rules/        项目规范与 agents.md
│   ├── scripts/      辅助脚本
│   └── tests/        测试文件
└── output/           最终交付物（按场景分子目录）
```

## 分类策略

1. **前置判断**：脚本、测试、草稿、配置文件等过程性文件直接归入 `process/` 对应子目录。
2. **第一层**：按扩展名匹配 `raw/pics`、`raw/docs` 或 `raw/data`。
3. **第二层**：扩展名无法判断时，读取文件头魔数识别类型。
4. **兜底**：仍无法识别时归入 `raw/others/`。

## 环境要求

- Python 3.10 及以上（脚本使用 `str | None` 类型语法）。
- 无第三方依赖，仅使用标准库。
