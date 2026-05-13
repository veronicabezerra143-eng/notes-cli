"""持久化存储层"""
import json
from pathlib import Path
from typing import Optional
from models import NotesDatabase, Note


class NotesStorage:
    """笔记存储管理"""

    def __init__(self, storage_path: Optional[Path] = None):
        if storage_path is None:
            home = Path.home()
            self.storage_dir = home / ".notes"
        else:
            self.storage_dir = storage_path.parent
            self.storage_path = storage_path

        self.storage_file = self.storage_dir / "notes.json"
        self._ensure_storage_dir()

    def _ensure_storage_dir(self):
        """确保存储目录存在"""
        self.storage_dir.mkdir(parents=True, exist_ok=True)

    def load(self) -> NotesDatabase:
        """从文件加载数据"""
        if not self.storage_file.exists():
            return NotesDatabase()

        try:
            with open(self.storage_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            return NotesDatabase.from_dict(data)
        except (json.JSONDecodeError, KeyError) as e:
            print(f"[WARN] 数据文件损坏，将重新创建: {e}")
            return NotesDatabase()

    def save(self, db: NotesDatabase):
        """保存数据到文件"""
        with open(self.storage_file, "w", encoding="utf-8") as f:
            json.dump(db.to_dict(), f, ensure_ascii=False, indent=2)

    def backup(self):
        """创建备份"""
        if self.storage_file.exists():
            import shutil
            backup_path = self.storage_file.with_suffix(".json.bak")
            shutil.copy2(self.storage_file, backup_path)
