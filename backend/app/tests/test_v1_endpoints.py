"""Smoke tests: every new /api/v1 resource answers for the demo user."""

from __future__ import annotations

from fastapi.testclient import TestClient
from sqlalchemy import inspect

from app.db.session import get_runtime

V1 = "/api/v1"


def test_migrations_create_cios_tables(client: TestClient, test_settings) -> None:
    tables = set(inspect(get_runtime(test_settings).engine).get_table_names())
    for name in (
        "videos",
        "video_assets",
        "experiments",
        "clip_projects",
        "publish_jobs",
        "assistant_conversations",
        "recommendations",
        "audit_logs",
    ):
        assert name in tables, name


def test_module_health(client: TestClient) -> None:
    rows = client.get(f"{V1}/health/modules").json()
    assert {r["key"] for r in rows} >= {"content", "audience", "repurposing", "assistant"}


def test_video_crud(client: TestClient) -> None:
    created = client.post(f"{V1}/videos", json={"title": "Budget travel in Goa"})
    assert created.status_code == 201, created.text
    vid = created.json()["id"]
    assert client.get(f"{V1}/videos/{vid}").json()["title"] == "Budget travel in Goa"
    assert (
        client.patch(f"{V1}/videos/{vid}", json={"title": "Goa on 5k"}).json()["title"]
        == "Goa on 5k"
    )
    assert client.delete(f"{V1}/videos/{vid}").status_code == 204
    assert client.get(f"{V1}/videos/{vid}").status_code == 404


def test_script_check_and_retention(client: TestClient) -> None:
    script = (
        "Did you know most people waste money in Goa? Here is how to avoid it. "
        "First, book the train early. Second, stay in the north. Finally, eat local."
    )
    res = client.post(f"{V1}/analysis/script-check", json={"script": script, "title": "Goa tips"})
    assert res.status_code == 200, res.text
    ret = client.post(f"{V1}/retention/script", json={"script": script})
    assert ret.status_code == 200, ret.text
    assert ret.json()["label"] == "predicted"


def test_packaging_titles_offline(client: TestClient) -> None:
    res = client.post(f"{V1}/packaging/titles", json={"topic": "budget travel in Goa", "k": 10})
    assert res.status_code == 200, res.text
    assert len(res.json()["titles"]) >= 5


def test_experiment_flow(client: TestClient) -> None:
    exp = client.post(f"{V1}/experiments", json={"name": "Title test", "variants": ["A", "B"]})
    assert exp.status_code == 201, exp.text
    eid = exp.json()["id"]
    v = exp.json()["variants"][0]["key"]
    assert (
        client.post(
            f"{V1}/experiments/{eid}/events",
            json={"variant": v, "impressions": 100, "conversions": 5},
        ).status_code
        == 200
    )
    assert "results" in client.get(f"{V1}/experiments/{eid}").json()


def test_creator_profile_and_sources(client: TestClient) -> None:
    assert client.get(f"{V1}/creators/me").status_code == 200
    src = client.post(
        f"{V1}/niche/sources", json={"kind": "rss", "url": "https://example.com/feed.xml"}
    )
    assert src.status_code == 201, src.text
    assert any(s["id"] == src.json()["id"] for s in client.get(f"{V1}/niche/sources").json())


def test_assistant_answers_offline(client: TestClient) -> None:
    res = client.post(f"{V1}/assistant/ask", json={"question": "What should I post this week?"})
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["answer"] and body["conversation_id"]


def test_privacy_export_and_erase_guard(client: TestClient) -> None:
    assert "user" in client.get(f"{V1}/privacy/export").json()
    assert client.post(f"{V1}/privacy/erase", params={"confirm": "nope"}).status_code == 400


def test_webhooks_verify(client: TestClient) -> None:
    assert client.get(f"{V1}/webhooks/youtube", params={"hub.challenge": "abc"}).text == "abc"
    assert client.get(f"{V1}/webhooks/meta", params={"hub.mode": "subscribe"}).status_code == 403
    assert client.post(f"{V1}/webhooks/meta", content=b"{}").status_code == 403


def test_jobs_and_recommendations_list(client: TestClient) -> None:
    assert client.get(f"{V1}/jobs").status_code == 200
    assert client.get(f"{V1}/recommendations").status_code == 200
    assert client.get(f"{V1}/publish/accounts").status_code == 200
