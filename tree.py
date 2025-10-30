from typing import List, Tuple
from gitObjects import GitObject


class Tree(GitObject):
    def __init__(self, entries: List[Tuple[str, str, str]] = None):
        self.entries = entries or []
        super().__init__("tree", self._serialize())
    
    def _serialize(self) -> bytes:
        content = b""
        for mode, name, obj_hash in sorted(self.entries):
            content += f"{mode} {name}\0".encode()
            content += bytes.fromhex(obj_hash)
        return content
    
    def add_entry(self, mode: str, name: str, obj_hash: str) -> None:
        self.entries.append((mode, name, obj_hash))
        self.content = self._serialize()

    @classmethod
    def from_content(cls, content: bytes) -> "Tree":
        tree = cls()
        i = 0

        while i < len(content):
            try:
                null_idx = content.index(b"\0", i)
            except ValueError:
                break
            mode_name = content[i:null_idx]
            mode, name = mode_name.split(b" ", 1)
            obj_hash = content[null_idx + 1:null_idx + 21].hex()
            tree.entries.append((mode.decode(), name.decode(), obj_hash))
            i = null_idx + 21
        return tree


# this is just a test comment