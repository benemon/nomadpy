# generated from surface.json: file=consul.go

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .models import Model
from . import resources as _resources
from . import tasks as _tasks


@dataclass
class Consul(Model):
    """Consul mirrors [api.Consul](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#Consul)."""
    namespace: str = ""
    cluster: str = ""
    partition: str = ""


@dataclass
class ConsulConnect(Model):
    """ConsulConnect mirrors [api.ConsulConnect](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#ConsulConnect)."""
    native: bool = False
    gateway: ConsulGateway | None = None
    sidecar_service: ConsulSidecarService | None = None
    sidecar_task: SidecarTask | None = None


@dataclass
class ConsulExposeConfig(Model):
    """ConsulExposeConfig mirrors [api.ConsulExposeConfig](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#ConsulExposeConfig)."""
    paths: list[ConsulExposePath] | None = None
    path: list[ConsulExposePath] | None = None


@dataclass
class ConsulExposePath(Model):
    """ConsulExposePath mirrors [api.ConsulExposePath](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#ConsulExposePath)."""
    path: str = ""
    protocol: str = ""
    local_path_port: int = 0
    listener_port: str = ""


@dataclass
class ConsulGateway(Model):
    """ConsulGateway mirrors [api.ConsulGateway](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#ConsulGateway)."""
    proxy: ConsulGatewayProxy | None = None
    ingress: ConsulIngressConfigEntry | None = None
    terminating: ConsulTerminatingConfigEntry | None = None
    mesh: ConsulMeshConfigEntry | None = None


@dataclass
class ConsulGatewayBindAddress(Model):
    """ConsulGatewayBindAddress mirrors [api.ConsulGatewayBindAddress](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#ConsulGatewayBindAddress)."""
    name: str = ""
    address: str = ""
    port: int = 0


@dataclass
class ConsulGatewayProxy(Model):
    """ConsulGatewayProxy mirrors [api.ConsulGatewayProxy](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#ConsulGatewayProxy)."""
    connect_timeout: int | None = None
    envoy_gateway_bind_tagged_addresses: bool = False
    envoy_gateway_bind_addresses: dict[str, ConsulGatewayBindAddress] | None = None
    envoy_gateway_no_default_bind: bool = False
    envoy_dns_discovery_type: str = field(default="", metadata={'json': 'EnvoyDNSDiscoveryType'})
    config: dict[str, Any] | None = None


@dataclass
class ConsulGatewayTLSConfig(Model):
    """ConsulGatewayTLSConfig mirrors [api.ConsulGatewayTLSConfig](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#ConsulGatewayTLSConfig)."""
    enabled: bool = False
    tls_min_version: str = field(default="", metadata={'json': 'TLSMinVersion'})
    tls_max_version: str = field(default="", metadata={'json': 'TLSMaxVersion'})
    cipher_suites: list[str] | None = None
    sds: ConsulGatewayTLSSDSConfig | None = field(default=None, metadata={'json': 'SDS'})


@dataclass
class ConsulGatewayTLSSDSConfig(Model):
    """ConsulGatewayTLSSDSConfig mirrors [api.ConsulGatewayTLSSDSConfig](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#ConsulGatewayTLSSDSConfig)."""
    cluster_name: str = ""
    cert_resource: str = ""


@dataclass
class ConsulHTTPHeaderModifiers(Model):
    """ConsulHTTPHeaderModifiers mirrors [api.ConsulHTTPHeaderModifiers](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#ConsulHTTPHeaderModifiers)."""
    add: dict[str, str] | None = None
    set: dict[str, str] | None = None
    remove: list[str] | None = None


@dataclass
class ConsulIngressConfigEntry(Model):
    """ConsulIngressConfigEntry mirrors [api.ConsulIngressConfigEntry](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#ConsulIngressConfigEntry)."""
    tls: ConsulGatewayTLSConfig | None = field(default=None, metadata={'json': 'TLS'})
    listeners: list[ConsulIngressListener] | None = None


@dataclass
class ConsulIngressListener(Model):
    """ConsulIngressListener mirrors [api.ConsulIngressListener](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#ConsulIngressListener)."""
    port: int = 0
    protocol: str = ""
    services: list[ConsulIngressService] | None = None


@dataclass
class ConsulIngressService(Model):
    """ConsulIngressService mirrors [api.ConsulIngressService](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#ConsulIngressService)."""
    name: str = ""
    hosts: list[str] | None = None
    tls: ConsulGatewayTLSConfig | None = field(default=None, metadata={'json': 'TLS'})
    request_headers: ConsulHTTPHeaderModifiers | None = None
    response_headers: ConsulHTTPHeaderModifiers | None = None
    max_connections: int | None = None
    max_pending_requests: int | None = None
    max_concurrent_requests: int | None = None


@dataclass
class ConsulLinkedService(Model):
    """ConsulLinkedService mirrors [api.ConsulLinkedService](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#ConsulLinkedService)."""
    name: str = ""
    ca_file: str = field(default="", metadata={'json': 'CAFile'})
    cert_file: str = ""
    key_file: str = ""
    sni: str = field(default="", metadata={'json': 'SNI'})


@dataclass
class ConsulMeshConfigEntry(Model):
    """ConsulMeshConfigEntry mirrors [api.ConsulMeshConfigEntry](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#ConsulMeshConfigEntry)."""


@dataclass
class ConsulMeshGateway(Model):
    """ConsulMeshGateway mirrors [api.ConsulMeshGateway](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#ConsulMeshGateway)."""
    mode: str = ""


@dataclass
class ConsulProxy(Model):
    """ConsulProxy mirrors [api.ConsulProxy](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#ConsulProxy)."""
    local_service_address: str = ""
    local_service_port: int = 0
    expose: ConsulExposeConfig | None = None
    expose_config: ConsulExposeConfig | None = None
    upstreams: list[ConsulUpstream] | None = None
    transparent_proxy: ConsulTransparentProxy | None = None
    config: dict[str, Any] | None = None


@dataclass
class ConsulSidecarService(Model):
    """ConsulSidecarService mirrors [api.ConsulSidecarService](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#ConsulSidecarService)."""
    tags: list[str] | None = None
    port: str = ""
    proxy: ConsulProxy | None = None
    disable_default_tcp_check: bool = field(default=False, metadata={'json': 'DisableDefaultTCPCheck'})
    meta: dict[str, str] | None = None


@dataclass
class ConsulTerminatingConfigEntry(Model):
    """ConsulTerminatingConfigEntry mirrors [api.ConsulTerminatingConfigEntry](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#ConsulTerminatingConfigEntry)."""
    services: list[ConsulLinkedService] | None = None


@dataclass
class ConsulTransparentProxy(Model):
    """ConsulTransparentProxy mirrors [api.ConsulTransparentProxy](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#ConsulTransparentProxy)."""
    uid: str = field(default="", metadata={'json': 'UID'})
    outbound_port: int = 0
    exclude_inbound_ports: list[str] | None = None
    exclude_outbound_ports: list[int] | None = None
    exclude_outbound_cidrs: list[str] | None = field(default=None, metadata={'json': 'ExcludeOutboundCIDRs'})
    exclude_uids: list[str] | None = field(default=None, metadata={'json': 'ExcludeUIDs'})
    no_dns: bool = field(default=False, metadata={'json': 'NoDNS'})


@dataclass
class ConsulUpstream(Model):
    """ConsulUpstream mirrors [api.ConsulUpstream](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#ConsulUpstream)."""
    destination_name: str = ""
    destination_namespace: str = ""
    destination_peer: str = ""
    destination_partition: str = ""
    destination_type: str = ""
    local_bind_port: int = 0
    datacenter: str = ""
    local_bind_address: str = ""
    local_bind_socket_path: str = ""
    local_bind_socket_mode: str = ""
    mesh_gateway: ConsulMeshGateway | None = None
    config: dict[str, Any] | None = None


@dataclass
class SidecarTask(Model):
    """SidecarTask mirrors [api.SidecarTask](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#SidecarTask)."""
    name: str = ""
    driver: str = ""
    user: str = ""
    config: dict[str, Any] | None = None
    env: dict[str, str] | None = None
    resources: _resources.Resources | None = None
    meta: dict[str, str] | None = None
    kill_timeout: int | None = None
    log_config: _tasks.LogConfig | None = None
    shutdown_delay: int | None = None
    kill_signal: str = ""
    volume_mounts: list[_tasks.VolumeMount] | None = None
    identities: list[_tasks.WorkloadIdentity] | None = None

# end generated
