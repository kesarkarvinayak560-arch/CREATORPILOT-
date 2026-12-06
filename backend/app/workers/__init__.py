"""Background workers (owner: M3): Celery app, tasks and the beat schedule.

Without ``CELERY_BROKER_URL`` (or without Celery installed) tasks run inline,
so development and tests need no broker.
"""
