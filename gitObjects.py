import hashlib
import zlib


class GitObject:
    def __init__(self, obj_type: str, content: bytes):
        self.type = obj_type
        self.content = content

    def hash(self) -> str:
        header = f"{self.type} {len(self.content)}\0".encode()
        return hashlib.sha1(header + self.content).hexdigest()

    def serialize(self) -> bytes:
        header = f"{self.type} {len(self.content)}\0".encode()
        return zlib.compress(header + self.content)

    @classmethod
    def deserialize(cls,data: bytes) -> "GitObject":
        decompressed = zlib.decompress(data)
        null_index = decompressed.index(b'\0')
        header = decompressed[:null_index]
        content = decompressed[null_index + 1:]
        obj_type, _ = header.split(b' ')
        return GitObject(obj_type.decode(), content)
