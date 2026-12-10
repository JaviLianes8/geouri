"""Synthetic parsing properties and executable public examples."""

from __future__ import annotations

import doctest
import random
import re
from decimal import Decimal
from pathlib import Path
from urllib.parse import unquote_plus, urlsplit

import pytest

import geouri
from geouri import GeoURI, GeoURIError, build, build_android_query, compare, parse, parse_android


def test_public_docstrings_and_guide() -> None:
    runner = doctest.DocTestRunner()
    parser = doctest.DocTestParser()
    for name in geouri.__all__:
        if name == "Reason":
            continue  # A Literal alias has no individual function or class docstring.
        doc = getattr(geouri, name).__doc__
        test = parser.get_doctest(doc, vars(geouri).copy(), name, "", 0)
        assert test.examples, name
        runner.run(test)
    assert runner.summarize().failed == 0
    guide = (Path(__file__).resolve().parents[1] / "GUIDE.md").read_text("utf8")
    blocks = re.findall(r"\x60\x60\x60python\n(.*?)\x60\x60\x60", guide, re.S)
    assert len(blocks) == 3
    for block in blocks:
        exec(compile(block, "GUIDE.md", "exec"), {})


@pytest.mark.parametrize("seed", [16, 29, 819, 1024])
def test_synthetic_decimal_and_query_roundtrips(seed: int) -> None:
    rng = random.Random(seed)
    for _ in range(300):
        lat = Decimal(rng.randrange(-89_999, 89_999)).scaleb(-3)
        lon = Decimal(rng.randrange(-179_999, 179_999)).scaleb(-3)
        label = " " + "".join(rng.choices("abc:()?+!é", k=rng.randrange(1, 25)))
        uri = build(lat, lon, params={"label": label})
        point = parse(uri)
        assert (point.lat, point.lon, point.params["label"]) == (float(lat), float(lon), label)
        assert parse(str(point)) == point
        assert hash(parse(str(point))) == hash(point)
        query = build_android_query(label)
        assert parse_android(query).query == unquote_plus(urlsplit(query).query[2:]) == label


def test_comparison_type_contract() -> None:
    with pytest.raises(TypeError, match="two GeoURI"):
        compare(GeoURI(0, 0), 42)  # type: ignore[arg-type]


def test_numerical_text_limits() -> None:
    with pytest.raises(GeoURIError) as caught:
        parse("geo:0,0," + "1" * 4097)
    assert caught.value.reason == "number"
    assert str(parse("geo:0,0," + "1" * 4096)).endswith("1" * 4096)
