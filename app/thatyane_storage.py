"""Persistência local dos tipos de serviço — módulo de Thatyane."""
import json
import os
import tempfile
from pathlib import Path


class ServiceTypeFile:
    def __init__(self, path):
        self.path = Path(path)

    def load(self):
        if not self.path.exists():
            return None
        with self.path.open(encoding="utf-8") as stream:
            tipos = json.load(stream)
        if not isinstance(tipos, dict):
            raise ValueError("O arquivo de tipos de serviço deve conter um objeto JSON.")
        return tipos

    def save(self, tipos):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.path.parent,
                                             prefix=".tipos-", suffix=".tmp", delete=False) as stream:
                temporary = stream.name
                json.dump(tipos, stream, ensure_ascii=False, indent=2)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, self.path)
        finally:
            if temporary and os.path.exists(temporary):
                os.unlink(temporary)
