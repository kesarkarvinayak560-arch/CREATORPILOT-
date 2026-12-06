"""Data platform helpers shared by the API and workers (owner: M3).

The folder name has a hyphen, so it is put on ``sys.path`` and its packages are
imported directly: ``from cache.cache_keys import ...``,
``from object_storage.storage_client import ...``, ``from eventing.job_events import ...``.
"""
