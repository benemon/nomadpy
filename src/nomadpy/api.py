from __future__ import annotations

import base64
import codecs
import http.client
import json
import os
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field, fields
from datetime import timedelta
from typing import Any
from collections.abc import Iterator

from .error_unexpected_response import UnexpectedResponseError

DEFAULT_ADDRESS = "http://127.0.0.1:4646"
ALL_NAMESPACES_NAMESPACE = "*"


@dataclass
class QueryOptions:
    """QueryOptions are used to parameterise a query."""

    region: str = ""
    namespace: str = ""
    allow_stale: bool = False
    wait_index: int = 0
    wait_time: timedelta | None = None
    prefix: str = ""
    params: dict[str, str] = field(default_factory=dict)
    headers: dict[str, str] = field(default_factory=dict)
    auth_token: str = field(default="", repr=False)
    filter: str = ""
    per_page: int = 0
    next_token: str = ""
    reverse: bool = False


@dataclass
class WriteOptions:
    """WriteOptions are used to parameterise a write."""

    region: str = ""
    namespace: str = ""
    auth_token: str = field(default="", repr=False)
    headers: dict[str, str] = field(default_factory=dict)
    idempotency_token: str = ""


@dataclass
class QueryMeta:
    """QueryMeta is used to return meta data about a query."""

    last_index: int = 0
    last_contact: timedelta = timedelta(0)
    known_leader: bool = False
    request_time: timedelta = timedelta(0)
    next_token: str = ""


@dataclass
class WriteMeta:
    """WriteMeta is used to return meta data about a write."""

    last_index: int = 0
    request_time: timedelta = timedelta(0)


@dataclass
class HttpBasicAuth:
    """HttpBasicAuth is sent as the Authorization header on every request."""

    username: str
    password: str = field(default="", repr=False)


@dataclass
class TLSConfig:
    """TLSConfig contains the parameters needed to configure TLS on the HTTP client."""

    ca_cert: str = ""
    ca_path: str = ""
    client_cert: str = ""
    client_key: str = ""
    tls_server_name: str = ""
    insecure: bool = False


@dataclass
class Config:
    """Config is used to configure the creation of a client."""

    address: str = ""
    region: str = ""
    secret_id: str = field(default="", repr=False)
    namespace: str = ""
    http_auth: HttpBasicAuth | None = None
    wait_time: timedelta | None = None
    tls_config: TLSConfig = field(default_factory=TLSConfig)
    headers: dict[str, str] = field(default_factory=dict)

    def __repr__(self) -> str:
        url = urllib.parse.urlsplit(self.address)
        shown = {f.name: getattr(self, f.name) for f in fields(self) if f.repr}
        shown["address"] = url._replace(netloc=url.netloc.rpartition("@")[2]).geturl()
        return "Config(" + ", ".join(f"{k}={v!r}" for k, v in shown.items()) + ")"


def default_config() -> Config:
    """default_config returns a default configuration for the client, read from the NOMAD_* environment."""
    config = Config(address=DEFAULT_ADDRESS)
    env = os.environ
    if v := env.get("NOMAD_ADDR"):
        config.address = v
    if v := env.get("NOMAD_REGION"):
        config.region = v
    if v := env.get("NOMAD_NAMESPACE"):
        config.namespace = v
    if auth := env.get("NOMAD_HTTP_AUTH"):
        username, _, password = auth.partition(":")
        config.http_auth = HttpBasicAuth(username, password)
    tls = config.tls_config
    if v := env.get("NOMAD_CACERT"):
        tls.ca_cert = v
    if v := env.get("NOMAD_CAPATH"):
        tls.ca_path = v
    if v := env.get("NOMAD_CLIENT_CERT"):
        tls.client_cert = v
    if v := env.get("NOMAD_CLIENT_KEY"):
        tls.client_key = v
    if v := env.get("NOMAD_TLS_SERVER_NAME"):
        tls.tls_server_name = v
    if v := env.get("NOMAD_SKIP_VERIFY"):
        # Go's strconv.ParseBool accepts these spellings and ignores anything else.
        if v in ("1", "t", "T", "TRUE", "true", "True"):
            tls.insecure = True
        elif v in ("0", "f", "F", "FALSE", "false", "False"):
            tls.insecure = False
    if v := env.get("NOMAD_TOKEN"):
        config.secret_id = v
    return config


def _ssl_context(tls: TLSConfig) -> ssl.SSLContext:
    if bool(tls.client_cert) != bool(tls.client_key):
        raise ValueError("Both client cert and client key must be provided")
    ctx = ssl.create_default_context(cafile=tls.ca_cert or None, capath=tls.ca_path or None)
    if tls.client_cert:
        ctx.load_cert_chain(tls.client_cert, tls.client_key)
    if tls.insecure:
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
    return ctx


class _ServerNameHTTPSHandler(urllib.request.HTTPSHandler):
    """Verifies the certificate against a fixed server name instead of the URL host, like Go's tls.Config.ServerName."""

    def __init__(self, context: ssl.SSLContext, server_name: str):
        super().__init__(context=context)
        self._server_name = server_name

    def https_open(self, req):
        server_name = self._server_name

        class Connection(http.client.HTTPSConnection):
            def connect(self):
                http.client.HTTPConnection.connect(self)
                self.sock = self._context.wrap_socket(self.sock, server_hostname=server_name)

        return self.do_open(Connection, req, context=self._context)


def _msec(d: timedelta) -> str:
    return f"{int(d.total_seconds() * 1000)}ms"


def _parse_index(headers, name: str) -> int:
    try:
        return int(headers.get(name, ""))
    except ValueError:
        return 0


class Client:
    """Client talks to one Nomad address. With no config it reads the NOMAD_* environment; an empty address falls back to NOMAD_ADDR, then 127.0.0.1:4646."""

    def __init__(self, config: Config | None = None):
        if config is None:
            config = default_config()
        if not config.address:
            config.address = default_config().address
        self.config = config
        self._url = urllib.parse.urlsplit(config.address)
        self._netloc = self._url.netloc.rpartition("@")[2]
        if self._url.scheme not in ("http", "https"):
            # Never echo the address as given: it may carry basic-auth userinfo.
            raise ValueError(f"invalid address '{self._url.scheme}://{self._netloc}': unsupported scheme")
        handlers = []
        self._ssl_context = None
        if self._url.scheme == "https":
            self._ssl_context = _ssl_context(config.tls_config)
            if config.tls_config.tls_server_name:
                handlers.append(_ServerNameHTTPSHandler(self._ssl_context, config.tls_config.tls_server_name))
            else:
                handlers.append(urllib.request.HTTPSHandler(context=self._ssl_context))
        self._opener = urllib.request.build_opener(*handlers)

        self.acl_auth = ACLAuth(self)
        self.acl_auth_methods = ACLAuthMethods(self)
        self.acl_binding_rules = ACLBindingRules(self)
        self.acl_identity = ACLIdentity(self)
        self.acl_policies = ACLPolicies(self)
        self.acl_roles = ACLRoles(self)
        self.acl_tokens = ACLTokens(self)
        self.agent = Agent(self)
        self.alloc_fs = AllocFS(self)
        self.allocations = Allocations(self)
        self.batch_queue = BatchQueue(self)
        self.csi_plugins = CSIPlugins(self)
        self.csi_volumes = CSIVolumes(self)
        self.deployments = Deployments(self)
        self.evaluations = Evaluations(self)
        self.event_stream = EventStream(self)
        self.host_volumes = HostVolumes(self)
        self.jobs = Jobs(self)
        self.operator = Operator(self)
        self.keyring = Keyring(self)
        self.namespaces = Namespaces(self)
        self.node_pools = NodePools(self)
        self.nodes = Nodes(self)
        self.quotas = Quotas(self)
        self.recommendations = Recommendations(self)
        self.regions = Regions(self)
        self.scaling = Scaling(self)
        self.search = Search(self)
        self.sentinel_policies = SentinelPolicies(self)
        self.services = Services(self)
        self.status = Status(self)
        self.system = System(self)
        self.task_group_host_volume_claims = TaskGroupHostVolumeClaims(self)
        self.variables = Variables(self)

    def address(self) -> str:
        return self.config.address

    def set_region(self, region: str) -> None:
        self.config.region = region

    def set_namespace(self, namespace: str) -> None:
        self.config.namespace = namespace

    def set_secret_id(self, secret_id: str) -> None:
        self.config.secret_id = secret_id

    def query(self, endpoint: str, q: QueryOptions | None = None) -> tuple[Any, QueryMeta]:
        return self._query("GET", endpoint, None, q)[1:]

    def put_query(self, endpoint: str, body: Any, q: QueryOptions | None = None) -> tuple[Any, QueryMeta]:
        return self._query("PUT", endpoint, body, q)[1:]

    def post_query(self, endpoint: str, body: Any, q: QueryOptions | None = None) -> tuple[Any, QueryMeta]:
        return self._query("POST", endpoint, body, q)[1:]

    def put(self, endpoint: str, body: Any, w: WriteOptions | None = None) -> tuple[Any, WriteMeta]:
        return self._write("PUT", endpoint, body, w)[1:]

    def post(self, endpoint: str, body: Any, w: WriteOptions | None = None) -> tuple[Any, WriteMeta]:
        return self._write("POST", endpoint, body, w)[1:]

    def delete(self, endpoint: str, body: Any = None, w: WriteOptions | None = None) -> tuple[Any, WriteMeta]:
        return self._write("DELETE", endpoint, body, w)[1:]

    def raw_query(self, endpoint: str, q: QueryOptions | None = None) -> tuple[bytes, QueryMeta]:
        """raw_query returns the undecoded response body."""
        _, raw, qm = self._query("GET", endpoint, None, q, decode=False)
        return raw, qm

    def request(self, method: str, endpoint: str, body: Any = None, opts: QueryOptions | WriteOptions | None = None,
                expected: tuple[int, ...] = (200,)) -> tuple[int, Any, QueryMeta | WriteMeta]:
        """request is the general form: any status in `expected` is returned instead of raised, with its decoded body."""
        if method == "GET" or isinstance(opts, QueryOptions):
            return self._query(method, endpoint, body, opts, expected)
        return self._write(method, endpoint, body, opts, expected)

    def stream_json(self, endpoint: str, q: QueryOptions | None = None, timeout: float | None = None) -> Iterator[Any]:
        """stream_json yields each JSON value of a streaming response as it arrives.

        The filesystem stream sends frames without newlines, so values are
        decoded from the byte stream as they complete. `timeout` bounds each
        wait for more bytes, as a socket timeout; close the generator to end
        the subscription.
        """
        params, headers, token = self._base_request(endpoint)
        token = self._apply_query_options(q, params, headers, token)
        resp = self._open("GET", endpoint, params, headers, token, None, (200,), timeout)
        decoder = json.JSONDecoder()
        utf8 = codecs.getincrementaldecoder("utf-8")()
        buffer = ""
        try:
            while chunk := resp.read1(65536):
                buffer += utf8.decode(chunk)
                while True:
                    buffer = buffer.lstrip()
                    if not buffer:
                        break
                    try:
                        value, end = decoder.raw_decode(buffer)
                    except json.JSONDecodeError:
                        break
                    buffer = buffer[end:]
                    yield value
        finally:
            resp.close()

    def websocket_target(self, endpoint: str, q: QueryOptions | None = None) -> tuple[str, dict[str, str], ssl.SSLContext | None, str]:
        """websocket_target returns the ws or wss URL of `endpoint` with the query options applied, the request headers, the TLS context and the server name to verify."""
        params, headers, token = self._base_request(endpoint)
        token = self._apply_query_options(q, params, headers, token)
        self._authorize(headers, token)
        scheme = "wss" if self._url.scheme == "https" else "ws"
        path = urllib.parse.urlsplit(endpoint).path
        url = urllib.parse.urlunsplit((scheme, self._netloc, path, urllib.parse.urlencode(params, doseq=True), ""))
        return url, headers, self._ssl_context, self.config.tls_config.tls_server_name

    def _query(self, method: str, endpoint: str, body: Any, q: QueryOptions | None,
               expected: tuple[int, ...] = (200,), decode: bool = True) -> tuple[int, Any, QueryMeta]:
        params, headers, token = self._base_request(endpoint)
        token = self._apply_query_options(q, params, headers, token)
        status, rtt, resp_headers, data = self._do(method, endpoint, params, headers, token, body, expected)
        qm = QueryMeta(
            last_index=_parse_index(resp_headers, "X-Nomad-Index"),
            last_contact=timedelta(milliseconds=_parse_index(resp_headers, "X-Nomad-LastContact")),
            known_leader=resp_headers.get("X-Nomad-KnownLeader") == "true",
            request_time=rtt,
            next_token=resp_headers.get("X-Nomad-NextToken", ""),
        )
        return status, (_decode(data) if decode else data), qm

    def _apply_query_options(self, q: QueryOptions | None, params: dict[str, list[str]], headers: dict[str, str], token: str) -> str:
        if q is not None:
            if q.region:
                params["region"] = [q.region]
            if q.namespace:
                params["namespace"] = [q.namespace]
            if q.auth_token:
                token = q.auth_token
            if q.allow_stale:
                params["stale"] = [""]
            if q.wait_index:
                params["index"] = [str(q.wait_index)]
            if q.wait_time:
                params["wait"] = [_msec(q.wait_time)]
            if q.prefix:
                params["prefix"] = [q.prefix]
            if q.filter:
                params["filter"] = [q.filter]
            if q.per_page:
                params["per_page"] = [str(q.per_page)]
            if q.next_token:
                params["next_token"] = [q.next_token]
            if q.reverse:
                params["reverse"] = ["true"]
            params.update({k: [v] for k, v in q.params.items()})
            headers.update(q.headers)
        return token

    def _write(self, method: str, endpoint: str, body: Any, w: WriteOptions | None,
               expected: tuple[int, ...] = (200,)) -> tuple[int, Any, WriteMeta]:
        params, headers, token = self._base_request(endpoint)
        if w is not None:
            if w.region:
                params["region"] = [w.region]
            if w.namespace:
                params["namespace"] = [w.namespace]
            if w.auth_token:
                token = w.auth_token
            if w.idempotency_token:
                params["idempotency_token"] = [w.idempotency_token]
            headers.update(w.headers)
        status, rtt, resp_headers, data = self._do(method, endpoint, params, headers, token, body, expected)
        wm = WriteMeta(last_index=_parse_index(resp_headers, "X-Nomad-Index"), request_time=rtt)
        return status, _decode(data), wm

    def _base_request(self, endpoint: str) -> tuple[dict[str, list[str]], dict[str, str], str]:
        # Values are lists, as in Go's url.Values: an endpoint's own query string may repeat a key
        # (?address=a&address=b) while the options replace a key outright.
        params: dict[str, list[str]] = {}
        if self.config.region:
            params["region"] = [self.config.region]
        if self.config.namespace:
            params["namespace"] = [self.config.namespace]
        if self.config.wait_time:
            params["wait"] = [_msec(self.config.wait_time)]
        # keep_blank_values so flag-style keys such as ?lock-acquire survive, as they do in Go.
        for k, v in urllib.parse.parse_qsl(urllib.parse.urlsplit(endpoint).query, keep_blank_values=True):
            params.setdefault(k, []).append(v)
        return params, dict(self.config.headers), self.config.secret_id

    def _do(self, method: str, endpoint: str, params: dict[str, list[str]], headers: dict[str, str], token: str, body: Any,
            expected: tuple[int, ...]):
        start = time.monotonic()
        resp = self._open(method, endpoint, params, headers, token, body, expected)
        rtt = timedelta(seconds=time.monotonic() - start)
        with resp:
            raw = resp.read()
        return resp.status, rtt, resp.headers, raw

    def _open(self, method: str, endpoint: str, params: dict[str, list[str]], headers: dict[str, str], token: str, body: Any,
              expected: tuple[int, ...], timeout: float | None = None):
        path = urllib.parse.urlsplit(endpoint).path
        url = urllib.parse.urlunsplit((self._url.scheme, self._netloc, path, urllib.parse.urlencode(params, doseq=True), ""))
        self._authorize(headers, token)
        data = body if body is None or isinstance(body, bytes) else json.dumps(body).encode()
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            resp = self._opener.open(req, timeout=timeout)
        except urllib.error.HTTPError as e:
            resp = e
        if resp.status not in expected:
            with resp:
                raw = resp.read()
            raise UnexpectedResponseError(resp.status, resp.reason, raw.decode(errors="replace").strip(), expected)
        return resp

    def _authorize(self, headers: dict[str, str], token: str) -> None:
        if self._url.username is not None:
            auth = f"{self._url.username}:{self._url.password or ''}"
        elif self.config.http_auth is not None:
            auth = f"{self.config.http_auth.username}:{self.config.http_auth.password}"
        else:
            auth = ""
        if auth:
            headers["Authorization"] = "Basic " + base64.b64encode(auth.encode()).decode()
        if token:
            headers["X-Nomad-Token"] = token


def _decode(raw: bytes) -> Any:
    if not raw:
        return None
    try:
        return json.loads(raw)
    except ValueError:
        # Accepted non-200 statuses may carry a plain-text body.
        return raw.decode(errors="replace").strip()


# Service modules import the option types above at module level, so they are imported only here, after those
# exist, and the package __init__ imports this module before any of them.
from .agent import Agent  # noqa: E402
from .acl import ACLAuth, ACLAuthMethods, ACLBindingRules, ACLIdentity, ACLPolicies, ACLRoles, ACLTokens  # noqa: E402
from .allocations import Allocations  # noqa: E402
from .batch_job_queue import BatchQueue  # noqa: E402
from .csi import CSIPlugins, CSIVolumes  # noqa: E402
from .deployments import Deployments  # noqa: E402
from .host_volume_claims import TaskGroupHostVolumeClaims  # noqa: E402
from .host_volumes import HostVolumes  # noqa: E402
from .evaluations import Evaluations  # noqa: E402
from .event_stream import EventStream  # noqa: E402
from .fs import AllocFS  # noqa: E402
from .jobs import Jobs  # noqa: E402
from .keyring import Keyring  # noqa: E402
from .namespace import Namespaces  # noqa: E402
from .node_pools import NodePools  # noqa: E402
from .nodes import Nodes  # noqa: E402
from .operator import Operator  # noqa: E402
from .quota import Quotas  # noqa: E402
from .recommendations import Recommendations  # noqa: E402
from .regions import Regions  # noqa: E402
from .scaling import Scaling  # noqa: E402
from .search import Search  # noqa: E402
from .sentinel import SentinelPolicies  # noqa: E402
from .services import Services  # noqa: E402
from .status import Status  # noqa: E402
from .system import System  # noqa: E402
from .variables import Variables  # noqa: E402
