"""Data access (owner: M3): small typed repositories over the ORM models.

Services use these instead of writing the same ownership-checked queries
again; every lookup of user data is scoped by ``user_id``.
"""

from app.repositories.base import Repository

__all__ = ["Repository"]
