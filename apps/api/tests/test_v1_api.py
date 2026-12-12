"""The v1 routes, against a throwaway SQLite database (aiosqlite) instead of Postgres.

The routes only use what both dialects speak, so the API contract is checked without a running
Postgres; the migration itself is checked by the db package's tests.
"""

import asyncio
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from conftest import build_app

CALLER_HEADERS = {"x-apps-token": "test-caller"}


@pytest.fixture
def database(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    from db import dispose_engine, metadata
    from db.engine import get_engine
    from env.db import env

    monkeypatch.setattr(env, "database_url", f"sqlite+aiosqlite:///{tmp_path}/loto.db")

    async def prepare() -> None:
        await dispose_engine()
        async with get_engine().begin() as connection:
            await connection.run_sync(metadata.create_all)

    asyncio.run(prepare())
    yield
    asyncio.run(dispose_engine())


@pytest.fixture
def client(database: None) -> TestClient:
    app: FastAPI = build_app()
    return TestClient(app, headers=CALLER_HEADERS)


def test_v1_refuses_a_request_without_a_caller_token(client: TestClient) -> None:
    response = client.get("/api/v1/participants", headers={"x-apps-token": ""})
    assert response.status_code == 401


def test_a_participant_is_added_listed_and_removed(client: TestClient) -> None:
    created = client.post("/api/v1/participants", json={"name": "Alice"})
    assert created.status_code == 201
    assert created.json()["name"] == "Alice"
    assert created.json()["grid_count"] == 0

    listed = client.get("/api/v1/participants")
    assert [participant["name"] for participant in listed.json()] == ["Alice"]

    removed = client.delete(f"/api/v1/participants/{created.json()['id']}")
    assert removed.status_code == 204
    assert client.get("/api/v1/participants").json() == []


def test_a_participant_refuses_an_empty_name(client: TestClient) -> None:
    assert client.post("/api/v1/participants", json={"name": "  "}).status_code == 422


def test_an_unknown_participant_is_a_404(client: TestClient) -> None:
    assert client.delete("/api/v1/participants/999").status_code == 404


def _participant_id(client: TestClient) -> int:
    return client.post("/api/v1/participants", json={"name": "Alice"}).json()["id"]


def test_a_random_grid_is_created_and_listed(client: TestClient) -> None:
    created = client.post("/api/v1/grids", json={"participant_id": _participant_id(client), "random": True})
    assert created.status_code == 201
    grid = created.json()
    assert len(grid["numbers"]) == 5
    assert 1 <= grid["chance_number"] <= 10

    listed = client.get("/api/v1/grids", params={"participant_id": grid["participant_id"]})
    assert [found["id"] for found in listed.json()] == [grid["id"]]


def test_a_grid_with_explicit_numbers_is_sorted(client: TestClient) -> None:
    created = client.post(
        "/api/v1/grids",
        json={"participant_id": _participant_id(client), "numbers": [9, 1, 40, 22, 7], "chance_number": 3},
    )
    assert created.status_code == 201
    assert created.json()["numbers"] == [1, 7, 9, 22, 40]


def test_a_grid_that_breaks_the_rules_is_a_422(client: TestClient) -> None:
    participant_id = _participant_id(client)
    assert (
        client.post("/api/v1/grids", json={"participant_id": participant_id, "numbers": [1, 1, 2, 3, 4], "chance_number": 1}).status_code
        == 422
    )
    assert (
        client.post("/api/v1/grids", json={"participant_id": participant_id, "numbers": [1, 2, 3, 4], "chance_number": 1}).status_code
        == 422
    )
    assert client.post("/api/v1/grids", json={"participant_id": participant_id}).status_code == 422


def test_a_grid_for_an_unknown_participant_is_a_404(client: TestClient) -> None:
    assert client.post("/api/v1/grids", json={"participant_id": 999, "random": True}).status_code == 404


def test_a_grid_can_be_removed(client: TestClient) -> None:
    created = client.post("/api/v1/grids", json={"participant_id": _participant_id(client), "random": True})
    assert client.delete(f"/api/v1/grids/{created.json()['id']}").status_code == 204
    assert client.get("/api/v1/grids").json() == []
    assert client.delete(f"/api/v1/grids/{created.json()['id']}").status_code == 404


def test_a_draw_is_drawn_recorded_and_ranked(client: TestClient) -> None:
    participant_id = _participant_id(client)
    grid = client.post(
        "/api/v1/grids", json={"participant_id": participant_id, "numbers": [1, 2, 3, 4, 5], "chance_number": 7}
    ).json()

    drawn = client.post("/api/v1/draws")
    assert drawn.status_code == 200
    draw = drawn.json()
    assert len(draw["numbers"]) == 5
    assert len(set(draw["numbers"])) == 5
    assert 1 <= draw["chance_number"] <= 10

    result = draw["results"][0]
    assert result["grid_id"] == grid["id"]
    assert result["participant_name"] == "Alice"
    assert result["matches"] == len(set(grid["numbers"]) & set(draw["numbers"]))
    assert result["chance_matched"] == (grid["chance_number"] == draw["chance_number"])

    expected_rank: int | None
    matches = result["matches"]
    if matches == 5:
        expected_rank = 1 if result["chance_matched"] else 2
    elif result["chance_matched"]:
        expected_rank = {4: 3, 3: 5, 2: 7, 1: 8, 0: 9}[matches]
    elif matches >= 3:
        expected_rank = {4: 4, 3: 6}[matches]
    else:
        expected_rank = None
    assert result["rank"] == expected_rank

    listed = client.get("/api/v1/draws")
    assert [found["id"] for found in listed.json()] == [draw["id"]]
    assert client.get(f"/api/v1/draws/{draw['id']}").json()["numbers"] == draw["numbers"]
    assert client.get("/api/v1/draws/999").status_code == 404


def test_a_draw_against_no_grid_has_no_results(client: TestClient) -> None:
    draw = client.post("/api/v1/draws").json()
    assert draw["results"] == []


def test_a_participant_removed_with_their_grids(client: TestClient) -> None:
    participant_id = _participant_id(client)
    client.post("/api/v1/grids", json={"participant_id": participant_id, "random": True})
    client.post("/api/v1/grids", json={"participant_id": participant_id, "random": True})
    assert len(client.get("/api/v1/grids").json()) == 2

    client.delete(f"/api/v1/participants/{participant_id}")
    assert client.get("/api/v1/grids").json() == []
