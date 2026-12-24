"""Docker client factory with optional TLS support."""
from __future__ import annotations

from typing import Any

import docker
from docker import errors
from docker.tls import TLSConfig

from .const import (
    CONF_DOCKER_TLS_CA_CERT,
    CONF_DOCKER_TLS_CLIENT_CERT,
    CONF_DOCKER_TLS_CLIENT_KEY,
    CONF_DOCKER_TLS_VERIFY,
)


# ------------------------------------------------------------------
def create_docker_client(
    base_url: str,
    tls_ca_cert: str | None = None,
    tls_client_cert: str | None = None,
    tls_client_key: str | None = None,
    tls_verify: bool = True,
) -> docker.DockerClient:
    """Create a docker client, using TLS when a certificate is configured.

    This is a blocking call and must be run in the executor.
    """
    tls_config: TLSConfig | None = None

    if tls_ca_cert or tls_client_cert or tls_client_key:
        if bool(tls_client_cert) != bool(tls_client_key):
            raise errors.TLSParameterError(
                "Client certificate and client key must be provided together"
            )

        tls_config = TLSConfig(
            client_cert=(
                (tls_client_cert, tls_client_key)
                if tls_client_cert and tls_client_key
                else None
            ),
            ca_cert=tls_ca_cert or None,
            verify=(tls_ca_cert or True) if tls_verify else False,
        )

    return docker.DockerClient(base_url, tls=tls_config)


# ------------------------------------------------------------------
def create_docker_client_from_config(
    base_url: str, config: dict[str, Any]
) -> docker.DockerClient:
    """Create a docker client from a sensor config dict."""
    return create_docker_client(
        base_url,
        config.get(CONF_DOCKER_TLS_CA_CERT),
        config.get(CONF_DOCKER_TLS_CLIENT_CERT),
        config.get(CONF_DOCKER_TLS_CLIENT_KEY),
        config.get(CONF_DOCKER_TLS_VERIFY, True),
    )
