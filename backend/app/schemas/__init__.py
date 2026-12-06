"""HTTP request and response models (owner: M3).

``core`` holds the original brief, account, media and auth models; ``v1`` the
models for the endpoints added with the CIOS layout. API modules import from
here, never from ``app.db``.
"""

from app.schemas.core import *  # noqa: F403
from app.schemas.v1 import *  # noqa: F403
