# 命令行记事本 (Notes CLI) — 规格说明

## 1. 项目概述

- **项目名称**: notes-cli
- **类型**: Python 命令行笔记管理工具
- **核心功能**: 轻量级笔记管理，支持分类标签、搜索、持久化存储
- **目标用户**: 开发者/技术用户，偏好 CLI 环境

## 2. 数据模型

### Note (笔记)
```json
{
  "id": "uuid4-string",
  "title": "笔记标题",
  "content": "笔记内容（支持多行）",
  "tags": ["tag1", "tag2"],
  "created_at": "ISO8601 timestamp",
  "updated_at": "ISO8601 timestamp"
}
```

### Storage
- 单文件 JSON 存储: `~/.notes/notes.json`
- 元数据文件: `~/.notes/meta.json` (标签列表、统计信息)

## 3. 功能列表

### 3.1 笔记管理
| 命令 | 功能 |
|------|------|
| `notes new <title> [-t tag1,tag2]` | 新建笔记 |
| `notes list [--tag TAG] [--search KEYWORD]` | 列出笔记 |
| `notes view <id>` | 查看笔记详情 |
| `notes edit <id> [-t tag1,tag2]` | 编辑笔记标题/内容/标签 |
| `notes delete <id>` | 删除笔记（确认提示） |
| `notes tags` | 列出所有标签及笔记数量 |

### 3.2 搜索功能
- 支持按标题搜索 (模糊匹配)
- 支持按内容搜索 (模糊匹配)
- 支持按标签筛选
- 搜索结果高亮关键词

### 3.3 标签系统
- 笔记支持多个标签
- 标签自动提取（从笔记内容分析常用词）
- 按标签统计笔记数量

## 4. CLI 接口设计

```
notes --help
notes new "我的笔记标题" -t work,python
notes list
notes list --tag work
notes list --search python
notes view <uuid>
notes edit <uuid> -t new-tags
notes delete <uuid>
notes tags
```

## 5. 持久化存储

- 存储路径: `~/.notes/notes.json`
- 启动时自动创建目录（如不存在）
- 所有操作立即持久化（无缓存）

## 6. 验收标准

- [x] 新建笔记并自动分配 UUID
- [x] 编辑笔记内容、标题、标签
- [x] 删除笔记（二次确认）
- [x] 按标签筛选笔记
- [x] 关键词搜索（标题+内容）
- [x] 笔记列表显示（ID、标题、标签、更新时间）
- [x] 数据持久化到 JSON 文件
- [x] 首次使用自动创建存储目录

## 7. 技术选型

- **语言**: Python 3.12+
- **依赖**: click (CLI框架), uuid, json, pathlib
- **无外部数据库**: 纯 JSON 文件存储
