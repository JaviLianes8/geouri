# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.0.0] - 2026-12-10

The ten public names from 0.2.0 are unchanged. Parsers now reject URIs over 65,536 characters,
and a plain decimal token is limited to 4,096 characters. The added `length` reason identifies
an oversized URI; numeric errors retain their own reason. Comparing non-GeoURI objects
through the standalone comparator now raises TypeError instead of AttributeError. Builders apply the same limits.

Library and CLI diagnostics no longer echo rejected values. The CLI accepts options among
positional URIs, adds `--version`, and reads standard input as UTF-8. Unavailable input
and failed standard output exit 1 without a traceback. If a diagnostic cannot be written
to standard error, the original status is preserved: 1 for invalid records or stream
errors, 2 for invalid arguments. JSON now escapes non-ASCII text on the wire;
the decoded field values are unchanged.

## [0.2.0]

### Added

- `GeoURIError.reason`, a closed set of causes exposed as the `Reason` type; errors pickle.
- `compare(a, b)`, equality and hashing on `GeoURI`, using RFC 5870 section 3.4.4 normalization: exact
  decimal numbers, `wgs84` as the default CRS, poles, date line, parameter order and
  case-insensitive names. When only unknown parameter values differ, `compare` returns
  `None`. Unlike the undefined RFC case for different unknown names, the library returns
  `False` when the sets of names differ.
- `str(GeoURI)` writes the canonical URI; `GeoURI.is_wgs84`.
- `build(..., params=...)` writes extra parameters with checked names and encoded values,
  and accepts `Decimal` numbers.
- The Android map intent form: `parse_android`, `build_android`, `build_android_query`
  and `AndroidGeo`.
- A `geouri` command (also `python -m geouri`) that prints canonical URIs or JSON.

### Changed

- `parse` follows the RFC 5870 grammar strictly: ASCII digits only, WGS-84 digit limits,
  `crs` then `u` before other parameters and each at most once, no repeated names, label
  names, valid parameter values, no trailing `;`, and clear reasons for a query or fragment.
- Ranges are checked on the exact decimal text and only for WGS-84.
- `build` writes the shortest exact decimal (no more rounding for very small numbers),
  omits `crs=wgs84`, writes longitude 0 at a pole, and refuses booleans and bad labels.
- `GeoURI` validates on construction and its `params` are a read-only mapping; it still
  pickles and copies.
- `build` refuses strings (0.1.0 converted them with `float()`); wrong argument types raise
  `TypeError` throughout.
- WGS-84 longitude -180 is written as 180. Extra parameters retain their order in the
  written URI, even though equality and hashing ignore that order.

## [0.1.0]

- First release: `parse` and `build` for geo: URIs (RFC 5870), covering latitude,
  longitude, optional altitude, the `u` uncertainty and `crs` parameters, arbitrary
  extra parameters, and coordinate range validation.
