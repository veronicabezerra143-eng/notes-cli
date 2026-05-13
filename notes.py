#!/usr/bin/env python3
"""命令行记事本 - 主程序"""
import sys
import click
from pathlib import Path

from models import Note, NotesDatabase
from storage import NotesStorage


# 全局存储实例
storage = NotesStorage()
db: NotesDatabase = None


def load_db():
    """加载数据库"""
    global db
    db = storage.load()


def save_db():
    """保存数据库"""
    storage.save(db)


def format_date(iso_str: str) -> str:
    """格式化日期显示"""
    try:
        from datetime import datetime
        dt = datetime.fromisoformat(iso_str)
        return dt.strftime("%Y-%m-%d %H:%M")
    except ValueError:
        return iso_str[:16]


def highlight_text(text: str, keyword: str) -> str:
    """高亮关键词"""
    if not keyword:
        return text
    import re
    pattern = re.compile(re.escape(keyword), re.IGNORECASE)
    return pattern.sub(lambda m: f"\033[1;33m{m.group()}\033[0m", text)


@click.group()
@click.version_option(version="1.0.0")
def cli():
    """📝 命令行记事本 - 简单的本地笔记管理工具"""
    load_db()


@cli.command()
@click.argument("title")
@click.option("-t", "--tag", "tags", multiple=True, help="标签（可指定多个）")
@click.option("-c", "--content", "content", default="", help="笔记内容")
def new(title: str, tags: tuple, content: str):
    """新建笔记"""
    note = Note(
        title=title,
        content=content,
        tags=list(tags) if tags else []
    )
    db.add(note)
    save_db()
    click.echo(f"✅ 笔记已创建: {note.id}")
    click.echo(f"   标题: {note.title}")
    if note.tags:
        click.echo(f"   标签: {', '.join(note.tags)}")


@cli.command(name="list")
@click.option("--tag", "filter_tag", help="按标签筛选")
@click.option("--search", "keyword", help="关键词搜索")
def list_notes(filter_tag: str, keyword: str):
    """列出笔记"""
    notes = db.search(keyword=keyword, tag=filter_tag)

    if not notes:
        if filter_tag:
            click.echo(f"📭 没有标签为 '{filter_tag}' 的笔记")
        elif keyword:
            click.echo(f"📭 没有包含 '{keyword}' 的笔记")
        else:
            click.echo("📭 暂无笔记")
        return

    # 计算列宽
    id_width = 8
    title_width = 30

    header = f"{'ID':<{id_width}} {'标题':<{title_width}} {'标签':<15} {'更新时间':<12}"
    click.echo("\n" + "=" * 80)
    click.echo(header)
    click.echo("-" * 80)

    for note in notes:
        tags_str = ",".join(note.tags[:3])
        if len(",".join(note.tags)) > 15:
            tags_str += "..."
        title_display = note.title[:title_width-2] + ".." if len(note.title) > title_width else note.title

        if keyword:
            title_display = highlight_text(title_display, keyword)
            tags_str = highlight_text(tags_str, keyword)

        click.echo(f"{note.id[:id_width]:<{id_width}} {title_display:<{title_width}} {tags_str:<15} {format_date(note.updated_at):<12}")

    click.echo("-" * 80)
    click.echo(f"共 {len(notes)} 条笔记")


@cli.command()
@click.argument("note_id")
@click.option("-k", "--keyword", help="高亮显示关键词")
def view(note_id: str, keyword: str):
    """查看笔记详情"""
    note = db.get(note_id)

    if not note:
        click.echo(f"❌ 找不到笔记: {note_id}", err=True)
        sys.exit(1)

    title_display = highlight_text(note.title, keyword) if keyword else note.title
    content_display = highlight_text(note.content, keyword) if keyword else note.content
    tags_display = highlight_text(", ".join(note.tags), keyword) if keyword else ", ".join(note.tags)

    click.echo("\n" + "=" * 60)
    click.echo(f"📝 标题: {title_display}")
    click.echo(f"🏷️  标签: {tags_display if note.tags else '(无)'}")
    click.echo(f"🕐 创建: {format_date(note.created_at)}")
    click.echo(f"📅 更新: {format_date(note.updated_at)}")
    click.echo(f"🔖 ID: {note.id}")
    click.echo("-" * 60)
    click.echo(content_display if note.content else "(空内容)")
    click.echo("=" * 60)


@cli.command()
@click.argument("note_id")
@click.option("-t", "--tag", "tags", multiple=True, help="新标签（留空则不修改）")
@click.option("--title", "new_title", help="新标题")
@click.option("--content", "new_content", help="新内容（支持多行）")
def edit(note_id: str, tags: tuple, new_title: str, new_content: str):
    """编辑笔记"""
    note = db.get(note_id)

    if not note:
        click.echo(f"❌ 找不到笔记: {note_id}", err=True)
        sys.exit(1)

    # 获取新内容（如果未指定，从stdin读取）
    content = new_content
    if content is None:
        click.echo("请输入笔记内容（输入 EOF 或 Ctrl+D 结束）:")
        try:
            content = click.get_text_stream('stdin').read()
        except (IOError, OSError):
            content = ""
            click.echo("[WARN] 读取输入失败，内容设为空", err=True)

    note.update(
        title=new_title if new_title else None,
        content=content if content else None,
        tags=list(tags) if tags else None
    )
    save_db()

    click.echo(f"✅ 笔记已更新: {note.id}")
    click.echo(f"   标题: {note.title}")
    click.echo(f"   标签: {', '.join(note.tags) if note.tags else '(无)'}")


@cli.command()
@click.argument("note_id")
@click.confirmation_option(prompt="确定要删除这条笔记吗？")
def delete(note_id: str):
    """删除笔记"""
    note = db.get(note_id)

    if not note:
        click.echo(f"❌ 找不到笔记: {note_id}", err=True)
        sys.exit(1)

    if db.delete(note_id):
        save_db()
        click.echo(f"🗑️  笔记已删除: {note.title}")
    else:
        click.echo(f"❌ 删除失败", err=True)
        sys.exit(1)


@cli.command()
def tags():
    """列出所有标签"""
    tag_counts = db.get_all_tags()

    if not tag_counts:
        click.echo("📭 暂无标签")
        return

    click.echo("\n🏷️  所有标签:\n")
    for tag, count in tag_counts.items():
        click.echo(f"   {tag:<20} ({count} 条笔记)")

    click.echo(f"\n共 {len(tag_counts)} 个标签")


@cli.command()
@click.argument("note_id")
@click.option("-s", "--save", is_flag=True, help="保存修改")
def open_editor(note_id: str, save: bool):
    """在编辑器中编辑笔记"""
    note = db.get(note_id)

    if not note:
        click.echo(f"❌ 找不到笔记: {note_id}", err=True)
        sys.exit(1)

    import tempfile
    import os

    # 创建临时文件
    with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False, encoding='utf-8') as tf:
        # 写入标题和内容
        tf.write(f"# {note.title}\n")
        if note.tags:
            tf.write(f"tags: {','.join(note.tags)}\n")
        tf.write("---\n")
        tf.write(note.content)
        temp_path = tf.name

    try:
        # 打开编辑器 (修复命令注入漏洞)
        import subprocess
        import shlex
        editor = os.environ.get('EDITOR', 'vim')
        # 使用 subprocess.run 列表参数，防止 Shell 注入
        exit_code = subprocess.run(shlex.split(editor) + [temp_path]).returncode

        if exit_code != 0:
            click.echo("❌ 编辑器退出失败", err=True)
            sys.exit(1)

        # 读取修改后的内容
        try:
            with open(temp_path, 'r', encoding='utf-8') as tf:
                lines = tf.readlines()
        except (IOError, OSError) as e:
            click.echo(f"❌ 读取编辑后文件失败: {e}", err=True)
            sys.exit(1)

        # 解析内容
        new_title = note.title
        new_tags = note.tags
        new_content_lines = []
        in_content = False

        for line in lines:
            if line.startswith("# "):
                new_title = line[2:].strip()
            elif line.startswith("tags:"):
                tag_str = line[5:].strip()
                new_tags = [t.strip() for t in tag_str.split(",") if t.strip()]
            elif line.startswith("---"):
                in_content = True
            elif in_content:
                new_content_lines.append(line)

        new_content = "".join(new_content_lines).strip()

        # 更新笔记
        note.update(title=new_title, content=new_content, tags=new_tags)

        if save or click.confirmation_option(prompt="保存修改？"):
            save_db()
            click.echo(f"✅ 笔记已保存: {note.id}")

    except Exception as e:
        click.echo(f"❌ 编辑过程出错: {e}", err=True)
        sys.exit(1)
    finally:
        os.unlink(temp_path)


if __name__ == "__main__":
    cli()
