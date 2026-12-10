# geouri 1.0.0 certification report

Reviewed revision: `beed4c3f747e59a4a570cd02e718e3bb030e7651`. Neither release archive contains this report.

## Final scorecard

| Item | Result | Evidence |
| --- | --- | --- |
| 1 | PASS | Ten exports and nine callable signatures compared with public 0.2.0. The installed differential check matched 588 synthetic cases; the added length reason is documented. |
| 2 | PASS | All ten public names resolve from `geouri`; the guide includes an executable example of `Reason`. |
| 3 | PASS | Public examples and doctests, including three executable guide blocks, ran against the candidate. |
| 4 | PASS | Strict mypy passed and the wheel ships `py.typed`. |
| 5 | PASS | Typed failures, bounded messages, and fixed CLI diagnostics. The CLI preserves status if a diagnostic cannot be written. |
| 6 | PASS | Contracts cover coordinate ranges, omitted altitude, uncertainty, extra parameters, equality, serial order and JSON precision. |
| 7 | PASS | Two pinned primary references (RFC 5870 and Android's historical intent documentation), 605 synthetic comparisons and 23 fictitious Android queries. No URI was dispatched. |
| 8 | PASS | Actual PyPI 0.2.0 upgrade and separate fresh wheel in a Windows 3.14.2 environment; both launchers, external import and pip check passed. Author also installed the sdist separately. |
| 9 | PASS | Windows and Ubuntu checked UTF-8 input, caller-owned streams, line limits, reader closure, unavailable descriptors and a full output device. |
| 10 | PASS | Eight native Windows interpreters and Ubuntu 3.14.4 verified against the installed package, with packaging checks exercised separately. |
| 11 | PASS | Both native archives passed strict Twine; README and guide describe features and limitations without claiming support from other apps. |
| 12 | PASS | Dated 1.0.0 changelog records deliberate behavior changes, UTF-8 input and status handling. |
| 13 | PASS | Version 1.0.0, Production/Stable, Python 3.10 through 3.14, MIT metadata and no runtime dependencies. |
| 14 | PASS | All 16 wheel entries and 38 sdist members inspected. RECORD, license, typing marker and console entry point verified. Raw upstream reference files are not shipped. |
| 15 | PASS | Ruff format and lint, strict mypy and pytest passed on the reviewed release. |
| 16 | PASS | A separate reviewer verified the exact archives, real 0.2.0 compatibility, nine interpreters, both mutation rounds and the documented distinction between RFC and library policy. |
| 17 | Ready | Release branch derives from main. Merge and registry verification are recorded separately. |
| 18 | PASS | All fourteen isolated author mutations were detected. An independent round detected all nineteen separate mutations. |
| 19 | PASS | Five distinct independent reviewers converged on the final candidate. |

## Interpreter results

| CPython | Passed | Skipped |
| --- | ---: | ---: |
| Windows 3.10.19 | 288 | 9 |
| Windows 3.11.9 | 288 | 9 |
| Windows 3.11.11 (Blender) | 288 | 9 |
| Windows 3.12.12 | 288 | 9 |
| Windows 3.13.2 | 288 | 9 |
| Windows 3.13.17 | 288 | 9 |
| Windows 3.14.2 | 288 | 9 |
| Windows 3.14.2t (GIL disabled) | 288 | 9 |
| Ubuntu 3.14.4 (WSL) | 295 | 2 |

Seven Windows skips require a POSIX full output device and were executed on Ubuntu. The two optional packaging tests were run in a separate Windows 3.13.17 pass: 290 tests passed with seven POSIX skips.

## Distribution and upgrade

The baseline wheel from public PyPI (0.2.0) had SHA-256 `7ca70a5d18ffb50dad6c372a142669ce08a4db026fab02bc622067ccf3345691`. The audited 1.0.0 wheel had SHA-256 `7800e93d2fcee65b08b43ed3575dddde16745a1a48c3904f0f9e5abc3cde215d`; the audited sdist had SHA-256 `ec73b44607194a75be42ca2431ab27a8b492388179237f5a0ddee37a20e35d8f`.

## Independent reviews

- A, Public API and docs: baseline compatibility, executable examples, and accurate documentation of canonical longitude, extra-parameter order, UTF-8 and exit codes. The documentation distinguishes the RFC's undefined comparison for differing unknown parameter sets from this library's existing False result.
- B, References: both primary-source pins, 605 synthetic comparisons and 23 synthetic Android query round trips.
- C, CLI and portability: UTF-8 and stream checks in Windows and Ubuntu, bounded records, preserved exit statuses and intact caller streams.
- D, Distribution: every archive member inspected against Git; official 0.2.0 upgrade, clean installation, both launchers and pip check verified.
- E, Mutation: nineteen independent changes detected by named checks; all tracked files restored after every trial. The suite passed before and after the round.