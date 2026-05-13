# notes-cli

📝 简洁高效的命令行记事本工具，支持标签管理、关键词搜索和持久化存储。

## 功能特性

- ✅ 快速创建笔记（支持标题、内容、多标签）
- ✅ 编辑笔记（标题、内容、标签）
- ✅ 删除笔记（支持短ID前缀匹配，二次确认）
- ✅ 笔记列表（表格展示，支持标签筛选、关键词搜索）
- ✅ 查看详情（支持关键词高亮显示）
- ✅ 标签统计（按数量排序）
- ✅ 数据持久化（自动保存到本地 JSON）
- ✅ 全局命令（安装后任意目录可用）

## 快速开始

### 1. 安装

```bash
git clone https://github.com/veronicabezerra143-eng/notes-cli.git
cd notes-cli
ln -sf $(pwd)/notes.py ~/.local/bin/notes
```

### 2. 创建第一条笔记

```bash
notes new "我的第一条笔记" -t idea -c "这是一个很棒的创意"
```

### 3. 查看所有笔记

```bash
notes list
```

### 4. 搜索笔记

```bash
notes list --search 创意
```

### 5. 查看详情

```bash
notes view <id>        # 使用完整 ID 或短 ID
```

## 完整命令参考

| 命令 | 说明 |
|------|------|
| `notes new "标题" -t tag1 -t tag2 -c "内容"` | 新建笔记 |
| `notes list` | 列出所有笔记 |
| `notes list --tag work` | 按标签筛选 |
| `notes list --search python` | 关键词搜索（标题、内容、标签高亮） |
| `notes view <id>` | 查看笔记详情（支持短ID） |
| `notes view <id> -k keyword` | 查看时高亮关键词 |
| `notes edit <id>` | 编辑笔记 |
| `notes delete <id>` | 删除笔记（需确认） |
| `notes tags` | 列出所有标签统计 |

## 数据存储

笔记数据保存在 `~/.notes/notes.json`，首次运行自动创建目录。

数据文件损坏时会自动备份为 `~/.notes/notes.json.corrupted`，并创建新的空数据库。

## 更多示例

```bash
# 工作笔记
notes new "工作周报" -t work -t weekly -c "本周完成项目开发"

# 技术笔记
notes new "Python技巧" -t python -c "使用列表推导式让代码更简洁"

# 生活笔记
notes new "购物清单" -t life -c "牛奶、面包、鸡蛋"

# 筛选和搜索
notes list --tag work
notes list --search Python
notes tags
```

## 项目信息

- 仓库：https://github.com/veronicabezerra143-eng/notes-cli
- 依赖：Python 3.8+, click
- 许可证：MIT
