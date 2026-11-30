# nomadpy

[![ci](https://github.com/benemon/nomadpy/actions/workflows/ci.yml/badge.svg)](https://github.com/benemon/nomadpy/actions/workflows/ci.yml) [![compat](https://github.com/benemon/nomadpy/actions/workflows/compat.yml/badge.svg)](https://github.com/benemon/nomadpy/actions/workflows/compat.yml) [![codeql](https://github.com/benemon/nomadpy/actions/workflows/codeql.yml/badge.svg)](https://github.com/benemon/nomadpy/actions/workflows/codeql.yml) [![release](https://github.com/benemon/nomadpy/actions/workflows/release.yml/badge.svg)](https://github.com/benemon/nomadpy/actions/workflows/release.yml) [![Dependabot Updates](https://github.com/benemon/nomadpy/actions/workflows/dependabot/dependabot-updates/badge.svg)](https://github.com/benemon/nomadpy/actions/workflows/dependabot/dependabot-updates) [![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/benemon/nomadpy/badge)](https://scorecard.dev/viewer/?uri=github.com/benemon/nomadpy) [![PyPI](https://img.shields.io/pypi/v/nomadpy)](https://pypi.org/project/nomadpy/)

Python client for the HashiCorp Nomad HTTP API, Community and Enterprise.
A port of the Go `api` package from `github.com/hashicorp/nomad`.
Documentation: https://benemon.github.io/nomadpy/

```python
from nomadpy import Client

client = Client()  # reads the NOMAD_* variables the Nomad CLI reads
print(client.status.leader())
```

The variables and their meaning are documented with the Nomad CLI:
https://developer.hashicorp.com/nomad/commands#environment-variables

The package has no dependencies. Allocation exec runs over a WebSocket and
needs the `exec` extra, `pip install 'nomadpy[exec]'`, which installs the
`websockets` package.

## Contributing

Test lanes, the drift guard and the generators are documented in
[Contributing](https://benemon.github.io/nomadpy/contributing/).

## Releases

A release is a tag `v<version>` matching `project.version` in
`pyproject.toml`. The release workflow refuses a tag that does not match,
requires a green test run for the tagged commit, builds the sdist and wheel,
publishes them to PyPI through trusted publishing from the `pypi`
environment, and creates the GitHub release with generated notes.

Prerequisites, once: a PyPI project `nomadpy` with this repository's
`release.yml` registered as a trusted publisher for the `pypi` environment,
and that environment created in the repository settings.
