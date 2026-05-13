"""持久化存储层"""
import json
import shutil
import tempfile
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
        try:
            self.storage_dir.mkdir(parents=True, exist_ok=True)
        except (OSError, PermissionError) as e:
            raise RuntimeError(f"无法创建存储目录 {self.storage_dir}: {e}") from e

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
            self._backup_corrupted()
            return NotesDatabase()
        except (OSError, PermissionError, UnicodeDecodeError) as e:
            print(f"[WARN] 无法读取数据文件: {e}")
            return NotesDatabase()

    def save(self, db: NotesDatabase):
        """保存数据到文件（原子写入）"""
        try:
            # 先写入临时文件，再原子 rename
            temp_fd, temp_path = tempfile.mkstemp(
                dir=self.storage_dir, suffix=".tmp"
            )
            try:
                with open(temp_fd, "w", encoding="utf-8", closefd=True) as f:
                    json.dump(db.to_dict(), f, ensure_ascii=False, indent=2)
                # 原子替换
                shutil.move(temp_path, self.storage_file)
            except Exception:
                # 清理临时文件
                try:
                    Path(temp_path).unlink(missing_ok=True)
                except OSError:
                    pass
                raise
        except (OSError, PermissionError) as e:
            raise RuntimeError(f"保存数据失败: {e}") from e

    def backup(self):
        """创建备份"""
        if self.storage_file.exists():
            backup_path = self.storage_file.with_suffix(".json.bak")
            try:
                shutil.copy2(self.storage_file, backup_path)
            except (OSError, PermissionError) as e:
                print(f"[WARN] 备份失败: {e}")

    def _backup_corrupted(self):
        """备份损坏的数据文件"""
        if self.storage_file.exists():
            corrupted_path = self.storage_file.with_suffix(".json.corrupted")
            try:
                shutil.copy2(self.storage_file, corrupted_path)
                print(f"[INFO] 已备份损坏文件到: {corrupted_path}")
            except (OSError, PermissionError) as e:
                print(f"[WARN] 无法备份损坏文件: {e}")
