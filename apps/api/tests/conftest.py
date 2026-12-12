from collections.abc import Iterator

"""Shared fixtures for the generated API tests."""

import pytest
from opentelemetry.sdk.metrics.export import InMemoryMetricReader
from api.routers.api.internal.health import draining
from env.telemetry import env as telemetry_env
from fastapi import FastAPI
from fastapi.testclient import TestClient
from mistralai_capabilities.fastapi.hooks import FastAPIHooks

telemetry_env.telemetry_enabled = False


def build_app(
    *,
    hooks: FastAPIHooks | None = None,
    routers: str = "api.routers",
    prefix: str = "",
) -> FastAPI:
    # Importing api.main constructs its module-level app, so do it only after telemetry is disabled.
    from api.main import create_app

    app = create_app(hooks=hooks if hooks is not None else FastAPIHooks.empty())
    if routers != "api.routers" or prefix:
        from mistralai_capabilities.fastapi.routing import create_api_router

        app.router.routes.clear()
        app.include_router(create_api_router(routers, prefix=prefix))
    app.dependency_overrides[draining] = lambda: False
    return app


@pytest.fixture
def client() -> TestClient:
    return TestClient(build_app())


class _MetricTotals:
    def __init__(self, reader: InMemoryMetricReader) -> None:
        self._reader = reader

    def total(self, name: str, attrs: dict[str, str] | None = None) -> float:
        data = self._reader.get_metrics_data()
        if data is None:
            return 0.0
        total = 0
        for resource_metric in data.resource_metrics:
            for scope_metric in resource_metric.scope_metrics:
                for metric in scope_metric.metrics:
                    if metric.name != name:
                        continue
                    for point in metric.data.data_points:
                        if attrs and not all(point.attributes.get(key) == value for key, value in attrs.items()):
                            continue
                        total += 1
        return float(total)


@pytest.fixture
def metric_reader() -> Iterator[_MetricTotals]:
    import opentelemetry.metrics._internal as metrics_api
    from opentelemetry.metrics import set_meter_provider
    from opentelemetry.sdk.metrics import MeterProvider
    from opentelemetry.sdk.metrics.export import InMemoryMetricReader

    metrics_api._METER_PROVIDER_SET_ONCE._done = False
    reader = InMemoryMetricReader()
    set_meter_provider(MeterProvider(metric_readers=[reader]))
    yield _MetricTotals(reader)
    metrics_api._METER_PROVIDER_SET_ONCE._done = False
    set_meter_provider(MeterProvider())
