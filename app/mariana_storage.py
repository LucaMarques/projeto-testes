"""Persistência local exclusiva das ordens de serviço de Mariana."""
import json
import os
import tempfile
from pathlib import Path


class OrderFile:
    def __init__(self, path):
        self.path = Path(path)

    def load(self):
        if not self.path.exists():
            return None
        with self.path.open(encoding="utf-8") as stream:
            orders = json.load(stream)
        if not isinstance(orders, dict):
            raise ValueError("O arquivo de ordens deve conter um objeto JSON.")
        return orders

    def save(self, orders):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.path.parent,
                                             prefix=".ordens-", suffix=".tmp", delete=False) as stream:
                temporary = stream.name
                json.dump(orders, stream, ensure_ascii=False, indent=2)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, self.path)
        finally:
            if temporary and os.path.exists(temporary):
                os.unlink(temporary)
