# generated from surface.json: file=resources.go

from __future__ import annotations

from dataclasses import dataclass, field

from .models import Model
from . import constraint as _constraint
from . import tasks as _tasks


@dataclass
class Attribute(Model):
    """Attribute mirrors [api.Attribute](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#Attribute)."""
    float_val: float | None = field(default=None, metadata={'json': 'Float', 'omitempty': True})
    int_val: int | None = field(default=None, metadata={'json': 'Int', 'omitempty': True})
    string_val: str | None = field(default=None, metadata={'json': 'String', 'omitempty': True})
    bool_val: bool | None = field(default=None, metadata={'json': 'Bool', 'omitempty': True})
    unit: str = ""


@dataclass
class CNIConfig(Model):
    """CNIConfig mirrors [api.CNIConfig](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#CNIConfig)."""
    args: dict[str, str] | None = None


@dataclass
class DNSConfig(Model):
    """DNSConfig mirrors [api.DNSConfig](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#DNSConfig)."""
    servers: list[str] | None = None
    searches: list[str] | None = None
    options: list[str] | None = None


@dataclass
class NUMAResource(Model):
    """NUMAResource mirrors [api.NUMAResource](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#NUMAResource)."""
    affinity: str = ""
    devices: list[str] | None = None


@dataclass
class NetworkResource(Model):
    """NetworkResource mirrors [api.NetworkResource](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#NetworkResource)."""
    mode: str = ""
    device: str = ""
    cidr: str = field(default="", metadata={'json': 'CIDR'})
    ip: str = field(default="", metadata={'json': 'IP'})
    dns: DNSConfig | None = field(default=None, metadata={'json': 'DNS'})
    reserved_ports: list[Port] | None = None
    dynamic_ports: list[Port] | None = None
    hostname: str = ""
    mbits: int | None = field(default=None, metadata={'json': 'MBits'})
    cni: CNIConfig | None = field(default=None, metadata={'json': 'CNI'})


@dataclass
class NodeDevice(Model):
    """NodeDevice mirrors [api.NodeDevice](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#NodeDevice)."""
    id: str = field(default="", metadata={'json': 'ID'})
    healthy: bool = False
    health_description: str = ""
    locality: NodeDeviceLocality | None = None


@dataclass
class NodeDeviceLocality(Model):
    """NodeDeviceLocality mirrors [api.NodeDeviceLocality](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#NodeDeviceLocality)."""
    pci_bus_id: str = field(default="", metadata={'json': 'PciBusID'})


@dataclass
class NodeDeviceResource(Model):
    """NodeDeviceResource mirrors [api.NodeDeviceResource](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#NodeDeviceResource)."""
    vendor: str = ""
    type: str = ""
    name: str = ""
    instances: list[NodeDevice] | None = None
    attributes: dict[str, Attribute] | None = None


@dataclass
class Port(Model):
    """Port mirrors [api.Port](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#Port)."""
    label: str = ""
    value: int = 0
    to: int = 0
    host_network: str = ""
    ignore_collision: bool = False


@dataclass
class RequestedDevice(Model):
    """RequestedDevice mirrors [api.RequestedDevice](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#RequestedDevice)."""
    name: str = ""
    count: int | None = None
    constraints: list[_constraint.Constraint] | None = None
    affinities: list[_tasks.Affinity] | None = None


@dataclass
class Resources(Model):
    """Resources mirrors [api.Resources](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#Resources)."""
    cpu: int | None = field(default=None, metadata={'json': 'CPU'})
    cores: int | None = None
    memory_mb: int | None = field(default=None, metadata={'json': 'MemoryMB'})
    memory_max_mb: int | None = field(default=None, metadata={'json': 'MemoryMaxMB'})
    disk_mb: int | None = field(default=None, metadata={'json': 'DiskMB'})
    networks: list[NetworkResource] | None = None
    devices: list[RequestedDevice] | None = None
    numa: NUMAResource | None = field(default=None, metadata={'json': 'NUMA'})
    secrets_mb: int | None = field(default=None, metadata={'json': 'SecretsMB'})
    iops: int | None = field(default=None, metadata={'json': 'IOPS'})

# end generated
