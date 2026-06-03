from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any


class FileCache:
    def __init__(self, root: Path | None = None, *, ttl_seconds: float | None = None) -> None:
        self.root = root or Path.cwd() / "runtime" / "cache"
        self.ttl_seconds = ttl_seconds

    def get_text(self, namespace: str, key: str) -> str | None:
        path = self._path(namespace, key, "txt")
        if not self._is_fresh(path):
            return None
        return path.read_text(encoding="utf-8")

    def set_text(self, namespace: str, key: str, value: str) -> None:
        path = self._path(namespace, key, "txt")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value, encoding="utf-8")

    def get_json(self, namespace: str, key: str) -> dict[str, Any] | None:
        path = self._path(namespace, key, "json")
        if not self._is_fresh(path):
            return None
        return json.loads(path.read_text(encoding="utf-8"))

    def set_json(self, namespace: str, key: str, value: dict[str, Any]) -> None:
        path = self._path(namespace, key, "json")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(value, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def _is_fresh(self, path: Path) -> bool:
        if not path.exists():
            return False
        if self.ttl_seconds is None:
            return True
        age = time.time() - path.stat().st_mtime
        return age <= self.ttl_seconds

    def _path(self, namespace: str, key: str, extension: str) -> Path:
        digest = hashlib.sha256(key.encode("utf-8")).hexdigest()
        return self.root / namespace / f"{digest}.{extension}"


class NullCache:
    def get_text(self, namespace: str, key: str) -> str | None:
        return None

    def set_text(self, namespace: str, key: str, value: str) -> None:
        return None

    def get_json(self, namespace: str, key: str) -> dict[str, Any] | None:
        return None

    def set_json(self, namespace: str, key: str, value: dict[str, Any]) -> None:
        return None
