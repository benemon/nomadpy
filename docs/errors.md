# Errors and editions

## UnexpectedResponseError

A response whose status is not one the method expects raises
[UnexpectedResponseError][nomadpy.error_unexpected_response.UnexpectedResponseError]
with `status_code`, `status_text`, `body` (the response body as text) and
`expected` (the statuses the method accepts). Most methods expect `200`.

```python
from nomadpy import Client, UnexpectedResponseError

client = Client()
try:
    client.jobs.info("missing")
except UnexpectedResponseError as e:
    print(e.status_code, e.body)  # 404 job not found
```

[Client.request][nomadpy.api.Client.request] is the general form: any
status in `expected` is returned with its decoded body instead of raised.

## ErrCASConflict

The checked variable operations (`checked_create`, `checked_update`,
`checked_delete`) raise
[ErrCASConflict][nomadpy.variables.ErrCASConflict] when the server's
modify index differs from `check_index`; `conflict` is the variable the
server holds.

## Other exceptions

| Exception | Raised by | When |
|---|---|---|
| `urllib.error.URLError` | Every request | The connection fails. |
| `ValueError` | `Client()` | The address scheme is not `http` or `https`, or a client certificate is given without its key, or the reverse. |
| `ValueError` | Some ACL, node pool and Sentinel policy methods, `Jobs.plan` | An argument fails validation, such as a missing name or ID. The request is not sent. |
| `LookupError` | `Variables.read`, `Jobs.version_by_tag` | The variable or the version tag does not exist. |
| `RuntimeError` | `Agent.join` | The agent answers the join with an error. |
| `TimeoutError` | [Streams](queries.md#streams), `Allocations.exec`, `Jobs.action_exec` | A wait for more data outlasts `timeout`. |
| `ImportError` | `Allocations.exec`, `Jobs.action_exec` | The `exec` extra is not installed. |
| `ConnectionError` | `Allocations.exec`, `Jobs.action_exec` | The server closes the connection before the command exits. |

## Editions

Community and Enterprise surfaces are implemented identically. There is no
client-side gating or licence detection: an Enterprise call against a
Community server is an ordinary failed request and raises
`UnexpectedResponseError` like any other non-2xx response. Enterprise
endpoints and fields are marked in the docstrings and in the
[Go and HTTP mapping](reference/mapping/index.md) as the
[Nomad API docs](https://developer.hashicorp.com/nomad/api-docs) mark them.

### Observed Community responses

Nomad Community {{ nomad_version }} answers Enterprise calls as follows. The integration
tests assert these responses.

| Request | Community response |
|---|---|
| `GET /v1/quotas`, `/v1/sentinel/policies`, `/v1/recommendations` | 501, body `Nomad Enterprise only endpoint` |
| `GET /v1/operator/license` | 204, empty body; `license_get` returns `None` |
| Namespace with `Quota` set | 500, body names the non-existent quota |
| Node pool with `SchedulerConfiguration` | 500, body `Feature "Node Pools Governance" is unlicensed` |
| Allocation task pause endpoints | 500, body `Enterprise only` |
| `POST /v1/operator/utilization` | 501, body `Nomad Enterprise only endpoint` |
| `PUT /v1/operator/license` | 501, body `Nomad Enterprise only endpoint`; licences are server configuration |
