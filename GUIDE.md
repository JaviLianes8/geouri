# Working with geographic URIs

Parsing and building are offline. Nothing here opens a map or looks up an address.
For example, these two artificial points represent the same place in the default CRS:

```python
from geouri import compare, parse

assert compare(parse("geo:90,1"), parse("geo:90,2")) is True
assert compare(parse("geo:1,2;x=A"), parse("geo:1,2;x=a")) is None
```

Coordinate values, including the WGS-84 date line, have a canonical spelling.
Serialization retains the order of extra parameters, although equality and hashing
ignore that order.

The Python float fields are convenient approximations. Use the canonical text to retain every
decimal digit or pass a Decimal to the builder. No global decimal context changes are needed.
Huge nonzero values outside the float range may appear as infinity in the float fields; the
exact URI remains finite. An absent altitude is not the same as altitude zero.

```python
from decimal import Decimal
from geouri import build, parse_android

assert build(0, 0, alt=Decimal("3.500")) == "geo:0,0,3.5"
assert parse_android("geo:0,0?q=tea+room").query == "tea room"
```

Both parsers accept at most 65,536 characters including the scheme and query. The URI limit
also applies to canonical builder output after percent encoding. A plain numeric token may
occupy at most 4,096 characters including its sign and decimal point. Direct Decimal inputs
must fit that width in canonical form; a zero is written as `0` regardless of its exponent.
The stricter WGS-84 integer digit counts still apply to latitude and longitude.

Python errors expose a machine-readable reason. A direct `GeoURIError(reason, message)` retains
the caller's own message. Library-generated validation errors and command-line diagnostics do
not quote rejected coordinates, labels or query fields. CLI status 0 means success, 1 means
an invalid URI or a stream error (including an output reader closing), and 2 means a usage error.
The command reads UTF-8 from standard input. Rejected URI lines do not stop the next input line. A broken output reader stops processing quietly.
The parser accepts a bounded subset of RFC 5870, including only UTF-8 parameter values.
Android query handling is separate from the RFC grammar.

The public `Reason` type is a Literal alias, not a constructor. Use it as an annotation:

```python
from geouri import GeoURIError, Reason

reason: Reason = "latitude-range"
assert GeoURIError(reason).reason == reason
```

`AndroidGeo` is a frozen result container. Direct construction only copies its extras mapping;
use `parse_android` to validate the URI grammar, zoom and query text. The standard pickle
protocol permits heterogeneous reconstruction arguments; the public data fields remain typed.
