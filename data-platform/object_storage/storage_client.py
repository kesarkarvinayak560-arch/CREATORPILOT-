"""Object storage: local disk in development, S3-compatible in production.

Keys look like ``uploads/<user>/<id>.mp4``; the first segment must be one of
the buckets in ``BUCKETS`` (they match the ``storage/`` folders). Keys are
validated so a crafted key can never escape the storage root.
"""

from __future__ import annotations

import os
import re
import shutil
from pathlib import Path
from typing import BinaryIO, Protocol

BUCKETS = ("uploads", "processed", "clips", "thumbnails", "exports")
_KEY = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]{0,500}$")


class StorageError(ValueError):
    pass


def validate_key(key: str) -> str:
    if not _KEY.match(key) or ".." in key.split("/") or key.startswith("/"):
        raise StorageError(f"invalid storage key: {key!r}")
    if key.split("/", 1)[0] not in BUCKETS:
        raise StorageError(f"unknown bucket in key {key!r}; use one of {BUCKETS}")
    return key


class StorageClient(Protocol):
    def put_bytes(self, key: str, data: bytes, content_type: str | None = None) -> str: ...

    def put_file(self, key: str, path: Path, content_type: str | None = None) -> str: ...

    def open(self, key: str) -> BinaryIO: ...

    def exists(self, key: str) -> bool: ...

    def delete(self, key: str) -> None: ...

    def local_path(self, key: str) -> Path | None: ...


class LocalStorage:
    def __init__(self, root: Path) -> None:
        self.root = root.resolve()
        for bucket in BUCKETS:
            (self.root / bucket).mkdir(parents=True, exist_ok=True)

    def _path(self, key: str) -> Path:
        path = (self.root / validate_key(key)).resolve()
        if self.root not in path.parents:
            raise StorageError(f"key escapes storage root: {key!r}")
        return path

    def put_bytes(self, key: str, data: bytes, content_type: str | None = None) -> str:
        path = self._path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return key

    def put_file(self, key: str, path: Path, content_type: str | None = None) -> str:
        target = self._path(key)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        return key

    def open(self, key: str) -> BinaryIO:
        return self._path(key).open("rb")

    def exists(self, key: str) -> bool:
        return self._path(key).is_file()

    def delete(self, key: str) -> None:
        self._path(key).unlink(missing_ok=True)

    def delete_prefix(self, prefix: str) -> int:
        base = self._path(prefix.rstrip("/") + "/x").parent
        if not base.is_dir():
            return 0
        count = sum(1 for p in base.rglob("*") if p.is_file())
        shutil.rmtree(base)
        return count

    def local_path(self, key: str) -> Path | None:
        return self._path(key)


class S3Storage:  # pragma: no cover - needs boto3 and a bucket
    """S3/MinIO/R2 storage. Each logical bucket is a prefix inside one real bucket."""

    def __init__(self, bucket: str, endpoint_url: str | None = None) -> None:
        import boto3

        self._s3 = boto3.client("s3", endpoint_url=endpoint_url)
        self._bucket = bucket

    def put_bytes(self, key: str, data: bytes, content_type: str | None = None) -> str:
        extra = {"ContentType": content_type} if content_type else {}
        self._s3.put_object(Bucket=self._bucket, Key=validate_key(key), Body=data, **extra)
        return key

    def put_file(self, key: str, path: Path, content_type: str | None = None) -> str:
        extra = {"ExtraArgs": {"ContentType": content_type}} if content_type else {}
        self._s3.upload_file(str(path), self._bucket, validate_key(key), **extra)
        return key

    def open(self, key: str) -> BinaryIO:
        return self._s3.get_object(Bucket=self._bucket, Key=validate_key(key))["Body"]

    def exists(self, key: str) -> bool:
        try:
            self._s3.head_object(Bucket=self._bucket, Key=validate_key(key))
            return True
        except Exception:
            return False

    def delete(self, key: str) -> None:
        self._s3.delete_object(Bucket=self._bucket, Key=validate_key(key))

    def local_path(self, key: str) -> Path | None:
        return None


def get_storage(root: Path | None = None) -> StorageClient:
    """``STORAGE_BACKEND=s3`` uses ``S3_BUCKET``/``S3_ENDPOINT_URL``; default is local disk."""
    if os.getenv("STORAGE_BACKEND", "local") == "s3":
        return S3Storage(os.environ["S3_BUCKET"], os.getenv("S3_ENDPOINT_URL"))
    return LocalStorage(root or Path(os.getenv("STORAGE_ROOT", "storage")))
