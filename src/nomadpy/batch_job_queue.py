from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from .models import Model

if TYPE_CHECKING:
    from .api import Client, QueryMeta, QueryOptions


class BatchQueue:
    """BatchQueue queries the experimental batch job queue endpoints."""

    def __init__(self, client: Client):
        self._client = client

    def jobs(self, q: QueryOptions | None = None) -> tuple[BatchJobQueueJobsResponse, QueryMeta]:
        resp, qm = self._client.query("/v1/queue/jobs", q)
        return BatchJobQueueJobsResponse.from_json(resp), qm

    def status(self, q: QueryOptions | None = None) -> tuple[BatchJobQueueStatusResponse, QueryMeta]:
        resp, qm = self._client.query("/v1/queue/status", q)
        return BatchJobQueueStatusResponse.from_json(resp), qm


# generated from surface.json: file=batch_job_queue.go

BATCH_QUEUE_TENANT_METADATA = "metadata"
BATCH_QUEUE_TENANT_NAMESPACE = "namespace"
BATCH_QUEUE_TYPE_DYNAMIC = "dynamic_priority"
BATCH_QUEUE_TYPE_FIFO = "fifo"
BATCH_QUEUE_TYPE_PASSTHROUGH = "passthrough"


@dataclass
class AgeConfig(Model):
    """AgeConfig mirrors [api.AgeConfig](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#AgeConfig)."""
    weight: int = 0
    max: int = 0


@dataclass
class BatchJobQueueJobsResponse(Model):
    """BatchJobQueueJobsResponse mirrors [api.BatchJobQueueJobsResponse](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#BatchJobQueueJobsResponse)."""
    type: str = ""
    workloads: Any = None


@dataclass
class BatchJobQueueStatusResponse(Model):
    """BatchJobQueueStatusResponse mirrors [api.BatchJobQueueStatusResponse](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#BatchJobQueueStatusResponse)."""
    type: str = ""
    status: Any = None


@dataclass
class BatchQueueConfig(Model):
    """BatchQueueConfig mirrors [api.BatchQueueConfig](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#BatchQueueConfig)."""
    constraint_timeout: int = 0
    dynamic_priority: DynamicQueueConfig | None = None
    fifo: FifoQueueConfig | None = None


@dataclass
class DynamicPriorityTenant(Model):
    """DynamicPriorityTenant mirrors [api.DynamicPriorityTenant](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#DynamicPriorityTenant)."""
    tenant_id: str = field(default="", metadata={'json': 'TenantID'})
    percentage_used: int = 0
    tenant_fairshare: dict[str, float] | None = None
    total_fairshare: dict[str, float] | None = None


@dataclass
class DynamicPriorityWorkload(Model):
    """DynamicPriorityWorkload mirrors [api.DynamicPriorityWorkload](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#DynamicPriorityWorkload)."""
    job_id: str = field(default="", metadata={'json': 'JobID'})
    tenant: str = ""
    status: str = ""
    position: int = 0
    adjusted_priority: int = 0
    base_priority: int = 0
    fairshare_adjustment: int = 0
    age_adjustment: int = 0
    cpu_adjustment: int = 0
    memory_adjustment: int = 0
    created_at: int = 0


@dataclass
class FifoQueueConfig(Model):
    """FifoQueueConfig mirrors [api.FifoQueueConfig](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#FifoQueueConfig)."""


@dataclass
class JobSizeConfig(Model):
    """JobSizeConfig mirrors [api.JobSizeConfig](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#JobSizeConfig)."""
    cpu_weight: int = 0
    cpu_max: int = 0
    memory_weight: int = 0
    memory_max: int = 0


@dataclass
class TenantFairshareConfig(Model):
    """TenantFairshareConfig mirrors [api.TenantFairshareConfig](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#TenantFairshareConfig)."""
    tenant_type: str = ""
    metadata_key: str = ""
    cpu_weight: int = 0
    memory_weight: int = 0
    exclude_alloc_statuses: list[str] | None = None


@dataclass
class Workload(Model):
    """Workload mirrors [api.Workload](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#Workload)."""
    job_id: str = field(default="", metadata={'json': 'JobID'})
    position: int = 0
    status: str = ""
    created_at: int = 0


@dataclass
class DynamicQueueConfig(Model):
    """DynamicQueueConfig mirrors [api.DynamicQueueConfig](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#DynamicQueueConfig)."""
    calc_interval: int = 0
    tenant_fairshare: TenantFairshareConfig = field(default_factory=TenantFairshareConfig)
    age: AgeConfig = field(default_factory=AgeConfig)
    job_size: JobSizeConfig = field(default_factory=JobSizeConfig)


# end generated
