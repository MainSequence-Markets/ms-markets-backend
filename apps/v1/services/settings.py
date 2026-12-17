from __future__ import annotations

from typing import Any

from msm.settings import DEFAULT_MARKETS_NAMESPACE, markets_namespace

from apps.v1.schemas.settings import ApiSettingsResponse
from apps.v1.version import API_VERSION, MS_MARKETS_VERSION

API_SETTINGS_APP_NAME = "MainSequence Markets Public API"
API_SETTINGS_APP_SCOPE = "apps/v1"
API_SETTINGS_OPENAPI_URL = "/openapi.json"
API_SETTINGS_SWAGGER_URL = "/docs"
API_SETTINGS_REDOC_URL = "/redoc"


def get_api_settings() -> ApiSettingsResponse:
    payload = _public_api_settings(
        app_name=API_SETTINGS_APP_NAME,
        app_scope=API_SETTINGS_APP_SCOPE,
        app_version=API_VERSION,
        ms_markets_version=MS_MARKETS_VERSION,
        openapi_url=API_SETTINGS_OPENAPI_URL,
        swagger_url=API_SETTINGS_SWAGGER_URL,
        redoc_url=API_SETTINGS_REDOC_URL,
    )
    return ApiSettingsResponse.model_validate(payload)


def _public_api_settings(
    *,
    app_name: str,
    app_scope: str,
    app_version: str,
    ms_markets_version: str,
    openapi_url: str,
    swagger_url: str,
    redoc_url: str,
) -> dict[str, Any]:
    namespace = markets_namespace()

    return {
        "app": {
            "name": app_name,
            "scope": app_scope,
            "version": app_version,
            "ms_markets_version": ms_markets_version,
        },
        "runtime": {
            "namespace": namespace,
            "default_namespace": DEFAULT_MARKETS_NAMESPACE,
            "management_mode": "platform_managed",
            "schema_mutation_allowed": False,
            "requires_migrations": True,
        },
        "documentation": {
            "openapi_url": openapi_url,
            "swagger_url": swagger_url,
            "redoc_url": redoc_url,
        },
        "assumptions": [
            {
                "key": "namespace",
                "label": "Markets namespace",
                "value": namespace,
                "source": "msm.settings",
                "description": (
                    "Runtime MetaTables and time-index table updaters resolve against this "
                    "namespace."
                ),
            },
            {
                "key": "runtime_bootstrap",
                "label": "Runtime bootstrap",
                "value": "startup_attachment",
                "source": "apps/v1 runtime bootstrap",
                "description": (
                    "The API attaches markets and pricing runtime tables during application "
                    "startup."
                ),
            },
            {
                "key": "schema_management",
                "label": "Schema management",
                "value": "migrations_required",
                "source": "apps/v1 runtime bootstrap",
                "description": (
                    "Schema mutation is not performed by this API; required MetaTable "
                    "migrations must already be applied."
                ),
            },
        ],
    }
