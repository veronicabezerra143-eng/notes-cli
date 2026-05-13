"""数据模型"""
import uuid
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import List, Optional


@dataclass
class Note:
    """笔记模型"""
    title: str
    content: str = ""
    tags: List[str] = field(default_factory=list)
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def update(self, title: Optional[str] = None, content: Optional[str] = None, tags: Optional[List[str]] = None):
        """更新笔记字段"""
        if title is not None:
            self.title = title
        if content is not None:
            self.content = content
        if tags is not None:
            self.tags = tags
        self.updated_at = datetime.now().isoformat()

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> Optional['Note']:
        """从字典创建 Note，数据损坏时返回 None"""
        try:
            if not isinstance(data, dict):
                return None
            return cls(
                title=data.get("title", "无标题"),
                content=data.get("content", ""),
                tags=data.get("tags", []),
                id=data.get("id", str(uuid.uuid4())),
                created_at=data.get("created_at", datetime.now().isoformat()),
                updated_at=data.get("updated_at", datetime.now().isoformat()),
            )
        except (TypeError, ValueError) as e:
            print(f"[WARN] 笔记数据解析失败: {e}")
            return None

    def matches(self, keyword: str) -> bool:
        """检查笔记是否匹配关键词"""
        keyword_lower = keyword.lower()
        return (
            keyword_lower in self.title.lower() or
            keyword_lower in self.content.lower() or
            any(keyword_lower in tag.lower() for tag in self.tags)
        )


@dataclass
class NotesDatabase:
    """笔记数据库（内存视图）"""
    notes: List[Note] = field(default_factory=list)
    version: int = 1

    def to_dict(self) -> dict:
        return {
            "version": self.version,
            "notes": [n.to_dict() for n in self.notes]
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'NotesDatabase':
        """从字典创建数据库，跳过损坏的笔记"""
        if not isinstance(data, dict):
            return cls()
        raw_notes = data.get("notes", [])
        notes = []
        for n in raw_notes:
            note = Note.from_dict(n)
            if note is not None:
                notes.append(note)
            else:
                print(f"[WARN] 跳过损坏的笔记数据: {n}")
        return cls(notes=notes, version=data.get("version", 1))

    def add(self, note: Note):
        self.notes.insert(0, note)

    def get(self, note_id: str) -> Optional[Note]:
        # 精确匹配
        for note in self.notes:
            if note.id == note_id:
                return note
        # 前缀匹配（支持短ID）
        matches = [note for note in self.notes if note.id.startswith(note_id)]
        if len(matches) == 1:
            return matches[0]
        return None

    def find(self, note_id: str) -> List[Note]:
        """查找所有匹配note_id前缀的笔记"""
        return [note for note in self.notes if note.id.startswith(note_id)]

    def delete(self, note_id: str) -> bool:
        """删除笔记，返回是否成功"""
        try:
            # 前缀匹配
            matches = self.find(note_id)
            if len(matches) == 1:
                self.notes.remove(matches[0])
                return True
            # 精确匹配
            for i, note in enumerate(self.notes):
                if note.id == note_id:
                    self.notes.pop(i)
                    return True
            return False
        except (ValueError, IndexError):
            return False

    def search(self, keyword: str = None, tag: str = None) -> List[Note]:
        results = self.notes
        if tag:
            results = [n for n in results if tag in n.tags]
        if keyword:
            results = [n for n in results if n.matches(keyword)]
        return results

    def get_all_tags(self) -> dict:
        """获取所有标签及对应笔记数量"""
        tag_counts = {}
        for note in self.notes:
            for tag in note.tags:
                tag_counts[tag] = tag_counts.get(tag, 0) + 1
        return dict(sorted(tag_counts.items(), key=lambda x: x[1], reverse=True))
