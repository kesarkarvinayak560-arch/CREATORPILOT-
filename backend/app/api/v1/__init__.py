"""Versioned HTTP API, mounted at ``settings.api_v1_prefix`` (``/api/v1``).

Owner: Member 3. One module per resource; each maps HTTP to schemas and
delegates to ``app.services`` or ``app.orchestration``. ``router.py`` joins them.
"""
