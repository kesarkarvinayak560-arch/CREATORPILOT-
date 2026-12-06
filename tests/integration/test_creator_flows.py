"""End-to-end flows through the API in-process: no network, offline LLM."""

from __future__ import annotations

from tests.conftest import load_fixture

V1 = "/api/v1"


def test_script_to_recommendations_flow(api_client) -> None:
    script = load_fixture("sample_script.txt")
    check = api_client.post(
        f"{V1}/analysis/script-check", json={"script": script, "title": "Goa on 5k"}
    )
    assert check.status_code == 200, check.text
    body = check.json()
    assert 0 <= body["overall_score"] <= 100
    assert body["label"] == "predicted"
    assert {p["key"] for p in body["breakdown"]} >= {"hook", "pacing"}

    titles = api_client.post(
        f"{V1}/packaging/titles", json={"topic": "Goa on a budget", "k": 10}
    ).json()
    report = api_client.post(
        f"{V1}/packaging/report",
        json={"topic": "Goa on a budget", "titles": [t["text"] for t in titles["titles"][:4]]},
    )
    assert report.status_code == 200, report.text
    assert set(report.json()["platform_fit"]) >= {"youtube", "instagram"}


def test_audience_and_competitor_flow(api_client) -> None:
    aud = api_client.post(
        f"{V1}/audience/analyze", json={"comments": load_fixture("sample_comments.json")}
    )
    assert aud.status_code == 200, aud.text
    assert aud.json()["questions"], "questions should be extracted from comments"
    assert len(api_client.get(f"{V1}/audience/insights").json()) == 1

    comp = api_client.post(
        f"{V1}/competitors/analyze", json={"competitors": load_fixture("sample_competitors.json")}
    )
    assert comp.status_code == 200, comp.text
    assert len(comp.json()["competitors"]) == 2


def test_experiment_reaches_a_result(api_client) -> None:
    exp = api_client.post(
        f"{V1}/experiments",
        json={"name": "Title test", "variants": ["Goa on 5k", "7 Goa mistakes"]},
    ).json()
    a, b = (v["key"] for v in exp["variants"])
    api_client.post(
        f"{V1}/experiments/{exp['id']}/events",
        json={"variant": a, "impressions": 4000, "conversions": 160},
    )
    api_client.post(
        f"{V1}/experiments/{exp['id']}/events",
        json={"variant": b, "impressions": 4000, "conversions": 260},
    )
    result = api_client.post(f"{V1}/experiments/{exp['id']}/evaluate")
    assert result.status_code == 200, result.text
    assert result.json()["winner"] == b


def test_privacy_export_contains_created_data(api_client) -> None:
    api_client.post(f"{V1}/videos", json={"title": "Export me"})
    export = api_client.get(f"{V1}/privacy/export").json()
    assert any(v["title"] == "Export me" for v in export["tables"]["videos"])
