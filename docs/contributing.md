# Contributing

The Go client package `github.com/hashicorp/nomad/api` is the reference
implementation, ported file by file: one Python module per Go file, the
same resource names, the same method set. When the Go package and the HTTP
docs disagree, the Go package wins. The
[API docs](https://developer.hashicorp.com/nomad/api-docs) decide which
endpoints and fields are Enterprise.

```
git clone https://github.com/benemon/nomadpy
cd nomadpy
python -m venv .venv
.venv/bin/pip install -e '.[dev,exec,docs]'
```

## Test lanes

Integration tests start dev agents from binaries named explicitly; the
HTTP layer is never mocked. There are no defaults: a lane whose variables
are unset is skipped.

| Variable | Lane |
|---|---|
| `NOMADPY_TEST_CE_BIN` | Community binary |
| `NOMADPY_TEST_ENT_BIN` and `NOMAD_LICENSE_PATH` | Enterprise binary and its licence |

```
NOMADPY_TEST_CE_BIN=$(which nomad) make test
```

`NOMAD_LICENSE_PATH` is Nomad's own variable, passed through to the agent.
The `NOMADPY_TEST_*` names belong to this project; no `NOMAD_`-prefixed
variable that Nomad itself does not define is added.

Unit tests cover model serialisation and request encoding; encoding is
asserted against a local recording HTTP server.

### Enterprise lane

Prerequisites: an Enterprise licence file, and `openssl` on the path for the
TLS tests.

1. Download `nomad_<version>+ent_<os>_<arch>.zip` and `nomad_<version>+ent_SHA256SUMS`
   from https://releases.hashicorp.com/nomad/ and verify the zip against the
   checksum file before you unpack it.
2. Export `NOMADPY_TEST_ENT_BIN` as the path of the unpacked binary and
   `NOMAD_LICENSE_PATH` as the path of the licence file.
3. Run `make test`. The quota and Sentinel tests skip themselves when the
   licence lacks the Governance & Policy module.

CI runs both lanes when the `NOMAD_LICENSE` repository secret is set.
Without it, for example on a fork, the Enterprise tests skip and the run is
still green, so a green run alone does not prove the Enterprise lane ran.

## Drift guard

`oracle/` holds a Go program that reads the pinned Go module and writes two
fixtures: `oracle/fixtures/surface.json`, the exported methods, struct
fields, named types and constants of every Go file, and
`oracle/fixtures/wire.json`, the HTTP requests the real Go client sends for
a fixed table of calls. `tests/test_drift.py` holds the Python package to
the surface and `tests/test_wire.py` replays the calls and compares the
requests. A gap is declared in `oracle/ledger.json`, always with a reason,
or by the rules in `tests/test_drift.py`: its docstring lists the shapes
exempt by rule. Anything else that differs is drift and fails.

The fixtures, models and reference pages are committed, so the tests and
the docs build need only Python. Go is needed to regenerate the fixtures.

```
make oracle   # regenerate the fixtures from the pinned version
make models   # regenerate the model dataclasses from the surface
make bump     # move the pin to upstream main, then regenerate the fixtures
make docs     # regenerate the reference pages, then build the site with --strict
```

After a bump, the failing drift tests list what the port must catch up on.

## Port a new Nomad API surface

1. Change the module: remove the file's ledger entry, port its methods and
   add its calls to the op table in `oracle/wire.go` and
   `tests/test_wire.py`.
2. Run `make oracle` to regenerate the fixtures.
3. Run `make models` to regenerate the model dataclasses.
4. Run `make docs` to regenerate the reference pages and build the site.
5. Run the tests. The drift tests pass without new ledger entries unless
   the gap is deliberate.

## Compatibility runs

`.nomad-version` pins the newest Nomad release for `ci`; a green `main` is
the compatibility claim for that release. The `compat` workflow runs weekly
against what moves: it bumps the oracle pin to upstream main and runs the
drift tests, builds Nomad from upstream main for the Community lane, and
takes the newest Enterprise release, which has no public source. A failure
opens an issue labelled `compat`, or comments on the open one for the same
versions. When a newer release appears it opens a PR moving
`.nomad-version`, which needs the `COMPAT_PR_TOKEN` repository secret.

## Set up COMPAT_PR_TOKEN

1. Create a fine-grained personal access token for this repository with
   read and write access to contents and pull requests.
2. Add it to the repository as the Actions secret `COMPAT_PR_TOKEN`.

Without the secret, the `compat` run notes the newer release in its summary
and opens no PR.

## Generators

`oracle/gen_models.py` writes the region between a
`# generated from surface.json` marker and `# end generated` in each module
that carries one. That region is never hand-edited: change the generator or
the marker's `only` and `mixins` lists and regenerate. Methods on a
generated class live in a mixin class defined above the region.

A model field declares how it maps to Go in its `field` metadata:

| Metadata | Meaning |
|---|---|
| `{"json": "JobID"}` | The JSON key, when it is not the capitalised form of the Python name (ID, JobID, TGUpdates). |
| `{"duration": "string"}` | A Go time.Duration that the Go client marshals as a duration string ("1h0m0s"). It is encoded and decoded as Go does. A zero value is sent as `""`, or as the spelling `"zero"` gives, such as `"0s"`. |
| `{"time": True}` | A Go time.Time. An empty value is sent as Go's zero time. |
| `{"omitempty": True}` | Mirrors the Go json tag. A None or zero value is left out of the encoding. |

`oracle/gen_docs.py` writes `docs/reference/api/`, one mkdocstrings page
per module, and `docs/reference/mapping/`, one table per service linking
each Python method to the Go methods it ports, the recorded request and
the Nomad API docs page. A `wire.json` op that matches no Python method
fails the generator; a cross-reference to a method that does not exist
fails the strict build. The `oracle` job of `ci` runs `make docs` on every
pull request and fails when the committed reference pages differ from the
generator's output.
