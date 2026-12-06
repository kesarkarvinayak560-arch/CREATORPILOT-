"""Object storage for uploads, clips and exports (data-platform ``object_storage``)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, BinaryIO

from app.core.config import Settings
from app.integrations.platform import ensure_repo_packages


class StorageService:
    def __init__(self, settings: Settings) -> None:
        ensure_repo_packages()
        from object_storage.storage_client import BUCKETS, LocalStorage, get_storage

        self.buckets = BUCKETS
        if settings.storage_backend == "s3":
            self.client: Any = get_storage()
        else:
            self.client = LocalStorage(settings.storage_dir)

    @staticmethod
    def key(bucket: str, user_id: str, name: str) -> str:
        return f"{bucket}/{user_id}/{name}"

    def put_bytes(self, key: str, data: bytes, content_type: str | None = None) -> str:
        return self.client.put_bytes(key, data, content_type)

    def put_file(self, key: str, path: Path, content_type: str | None = None) -> str:
        return self.client.put_file(key, path, content_type)

    def open(self, key: str) -> BinaryIO:
        return self.client.open(key)

    def exists(self, key: str) -> bool:
        return self.client.exists(key)

    def delete(self, key: str) -> None:
        self.client.delete(key)

    def local_path(self, key: str) -> Path | None:
        return self.client.local_path(key)

    def owns(self, key: str, user_id: str) -> bool:
        parts = key.split("/")
        return len(parts) >= 3 and parts[1] == user_id

    def delete_user(self, user_id: str) -> int:
        """Remove every object under ``<bucket>/<user_id>/`` (local backend)."""
        removed = 0
        if hasattr(self.client, "delete_prefix"):
            for bucket in self.buckets:
                removed += self.client.delete_prefix(f"{bucket}/{user_id}")
        return removed
