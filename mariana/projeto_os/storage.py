"""Armazenamento JSON isolado das rotas da aplicação de Mariana."""
import json
import os
import tempfile
from pathlib import Path


class OrderFile:
    def __init__(self, path):
        self.path = Path(path)

    def load(self):
        if not self.path.exists():
            return {}
        rows = json.loads(self.path.read_text(encoding="utf-8"))
        if not isinstance(rows, dict):
            raise ValueError("Arquivo JSON inválido.")
        return rows

    def save(self, rows):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.path.parent,
                                             prefix=".ordens-", suffix=".tmp", delete=False) as stream:
                temporary = stream.name
                json.dump(rows, stream, ensure_ascii=False, indent=2)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, self.path)
        finally:
            if temporary and os.path.exists(temporary):
                os.unlink(temporary)
