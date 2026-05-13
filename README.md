# notes-cli

命令行记事本程序，支持笔记的增删改查、标签管理和搜索。

## 安装

```bash
git clone https://github.com/veronicabezerra143-eng/notes-cli.git
cd notes-cli
ln -sf $(pwd)/notes.py ~/.local/bin/notes
```

## 使用方法

| 命令 | 说明 |
|------|------|
| `notes new "标题" -t tag1 -t tag2 -c "内容"` | 新建笔记 |
| `notes list` | 列出所有笔记 |
| `notes list --tag work` | 按标签筛选 |
| `notes list --search python` | 关键词搜索 |
| `notes view <id>` | 查看笔记详情（支持短ID） |
| `notes edit <id>` | 编辑笔记 |
| `notes delete <id>` | 删除笔记（需确认） |
| `notes tags` | 列出所有标签统计 |

## 数据存储

笔记数据保存在 `~/.notes/notes.json`，首次运行自动创建目录。

## 示例

```bash
notes new "工作周报" -t work -t weekly -c "本周完成项目开发"
notes new "Python技巧" -t python -c "使用列表推导式让代码更简洁"
notes list
notes list --search 工作
notes tags
```
