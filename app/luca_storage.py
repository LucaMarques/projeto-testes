"""Persistência local dos serviços do módulo de Luca."""
import json
import os
import tempfile
from pathlib import Path


class ServiceFile:
    def __init__(self, path):
        self.path = Path(path)

    def load(self):
        if not self.path.exists():
            return None
        with self.path.open(encoding="utf-8") as stream:
            services = json.load(stream)
        if not isinstance(services, dict):
            raise ValueError("O arquivo de serviços deve conter um objeto JSON.")
        return services

    def save(self, services):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.path.parent,
                                             prefix=".servicos-", suffix=".tmp", delete=False) as stream:
                temporary = stream.name
                json.dump(services, stream, ensure_ascii=False, indent=2)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, self.path)
        finally:
            if temporary and os.path.exists(temporary):
                os.unlink(temporary)
