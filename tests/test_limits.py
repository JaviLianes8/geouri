"""Public size limits and errors for synthetic coordinates and query text."""

from __future__ import annotations

import io
from decimal import Decimal

import pytest

from geouri import GeoURIError, build, build_android_query, parse, parse_android
from geouri._cli import main


@pytest.mark.parametrize("reader", [parse, parse_android])
def test_uri_limit(reader: object) -> None:
    prefix = "geo:1,2;name="
    at_limit = prefix + "x" * (65_536 - len(prefix))
    assert reader(at_limit)  # type: ignore[operator]
    with pytest.raises(GeoURIError) as caught:
        reader(at_limit + "x")  # type: ignore[operator]
    assert caught.value.reason == "length"


def test_number_width_bound() -> None:
    assert build(0, 0, alt=Decimal("1e4095")).endswith("1" + "0" * 4095)
    for value in (Decimal("1e4096"), Decimal("1e-4095"), Decimal("-1e4095")):
        with pytest.raises(GeoURIError) as caught:
            build(0, 0, alt=value)
        assert caught.value.reason == "number"


def test_decimal_zero_is_not_expanded() -> None:
    assert build(0, 0, alt=Decimal("0e999999")) == "geo:0,0,0"


def test_encoded_length_is_checked_on_output() -> None:
    with pytest.raises(GeoURIError) as caught:
        build(0, 0, params={"note": " " * 22_000})
    assert caught.value.reason == "length"
    with pytest.raises(GeoURIError) as caught:
        build_android_query(" " * 22_000)
    assert caught.value.reason == "length"


@pytest.mark.parametrize(
    "text",
    [
        "private-marker",
        "geo:private-marker,2",
        "geo:1,2;private-marker?",
        "geo:1,2;x=private-marker%1",
        "geo:1,2;x=private-marker%ff",
        "geo:1,2?z=private-marker",
        "geo:1,2?q=private-marker%xx",
    ],
)
def test_diagnostics_do_not_repeat_inputs(text: str) -> None:
    with pytest.raises(GeoURIError) as caught:
        parse_android(text)
    assert "private-marker" not in str(caught.value)
    out, err = io.StringIO(), io.StringIO()
    assert main(["--android", text], stdout=out, stderr=err) == 1
    assert "private-marker" not in err.getvalue()


def test_input_after_oversized_record_is_preserved() -> None:
    src = io.StringIO("x" * 70_000 + "\r\ngeo:1,2\r\n")
    out, err = io.StringIO(), io.StringIO()
    assert main([], stdin=src, stdout=out, stderr=err) == 1
    assert out.getvalue() == "geo:1,2\n"
    assert err.getvalue() == "invalid (length)\n"
