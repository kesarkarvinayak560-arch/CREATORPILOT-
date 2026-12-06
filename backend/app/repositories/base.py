"""Generic repository: get / list / add / delete, always scoped to an owner."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any, Generic, TypeVar

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.db.base import Base

ModelT = TypeVar("ModelT", bound=Base)


class Repository(Generic[ModelT]):
    def __init__(self, db: Session, model: type[ModelT], *, label: str | None = None) -> None:
        self.db = db
        self.model = model
        self.label = label or model.__name__

    def _col(self, name: str) -> Any:
        return getattr(self.model, name)

    def get(self, id_: str) -> ModelT | None:
        return self.db.get(self.model, id_)

    def get_owned(self, id_: str, user_id: str) -> ModelT:
        row = self.db.scalar(
            select(self.model).where(self._col("id") == id_, self._col("user_id") == user_id)
        )
        if row is None:
            code = self.model.__tablename__.rstrip("s") + "_not_found"
            raise NotFoundError(
                f"We couldn't find that {self.label.lower()}.",
                title=f"{self.label} not found",
                code=code,
            )
        return row

    def list_owned(
        self, user_id: str, *, limit: int = 50, offset: int = 0, **filters: Any
    ) -> Sequence[ModelT]:
        stmt = select(self.model).where(self._col("user_id") == user_id)
        for key, value in filters.items():
            if value is not None:
                stmt = stmt.where(self._col(key) == value)
        if hasattr(self.model, "created_at"):
            stmt = stmt.order_by(self._col("created_at").desc())
        return self.db.scalars(stmt.limit(limit).offset(offset)).all()

    def add(self, row: ModelT, *, commit: bool = True) -> ModelT:
        self.db.add(row)
        if commit:
            self.db.commit()
            self.db.refresh(row)
        return row

    def delete_owned(self, id_: str, user_id: str) -> None:
        self.get_owned(id_, user_id)
        self.db.execute(
            delete(self.model).where(self._col("id") == id_, self._col("user_id") == user_id)
        )
        self.db.commit()
