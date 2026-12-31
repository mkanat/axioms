# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Exercise literal source checks on fictional templates and conflicting claims."""

from __future__ import annotations

import unittest
from io import BytesIO
from xml.etree import ElementTree as ET  # ruff: ignore[suspicious-xml-etree-import] - fixed inline fixture

from ai.training.corpus.entries.markup import check, replay, scan, uses

ROWS = """==German==
# First
#: {{syn|en|skip this}}
==English==
===Verb===
# Say something.
#: {{syn|en|again|Thesaurus:again|alt1=ignore|done}}
#: {{ant|en|again}}
#: {{ant|fr|wrong language}}
## Second
##: {{near-syn|en|something}}
#: {{ant|en|wrong depth}}
<!--
# New
#: {{syn|en|inside comment}}
-->
#: {{ant|en|[[linked]]}}
===Further reading===
#: {{syn|en|wrong section}}
==French==
# Last
#: {{syn|en|wrong language}}"""


class Markup(unittest.TestCase):
    """Verify no automatic substitution or cross-language joins."""

    def test_templates(self) -> None:
        """Keep only literal English arguments and the correct preceding line."""
        page = scan.Page("x", 123, 456, ROWS)
        self.assertEqual(
            list(scan.literal(page)),
            [
                scan.Link("x", "again", "synonyms", 123, 456, 6, 7, 2, "syn"),
                scan.Link("x", "done", "synonyms", 123, 456, 6, 7, 5, "syn"),
                scan.Link("x", "again", "antonyms", 123, 456, 6, 8, 2, "ant"),
                scan.Link("x", "something", "near", 123, 456, 10, 11, 2, "near-syn"),
            ],
        )

    def test_masks(self) -> None:
        """Exclude a line even if only a different target contains hidden text."""
        page = scan.Page(
            "x",
            123,
            456,
            """==English==
# List
#: {{syn|en|start|<!--gone-->|again}}
#: {{ant|en|start|<ref>note</ref>}}
#: {{syn|en|after}}""",
        )
        self.assertEqual([x.target for x in scan.literal(page)], ["after"])

    def test_example(self) -> None:
        """Require a single bold segment and the original English marker."""
        text = """==English==
# One
#: {{ux|en|A '''b''' word.}}
#: {{usex|en|A '''b''' word.|other}}
#: {{uxi|en|'''b''' or '''B'''?}}
#: {{ux|en|A '''b''' word.<!--extra-->}}
==French==
#: {{ux|en|A '''b''' word.}}"""
        self.assertEqual(list(uses.literal(text)), [(3, "A b word.", 2, 3)])

    def test_xml(self) -> None:
        """Resolve XML escapes and keep the direct page and revision IDs."""
        body = "<revision><id>73</id><contributor><id>31</id></contributor><text>x &amp; y</text></revision>"
        xml = f"""<mediawiki xmlns="{scan.NS[1:-1]}">
            <page><ns>1</ns><title>A</title><id>55</id>{body}</page>
            <page><ns>0</ns><title>A &amp; B</title><id>13</id>{body}</page>
            <page><ns>0</ns><title>B</title><id>27</id>{body}</page>
        </mediawiki>"""
        self.assertEqual(
            list(scan.pages(BytesIO(xml.encode()))),
            [scan.Page("A & B", 13, 73, "x & y"), scan.Page("B", 27, 73, "x & y")],
        )
        with self.assertRaises(ValueError):
            list(scan.pages(BytesIO(xml.replace(body, body + body).encode())))

    def test_pairs(self) -> None:
        """Distinct spellings, direction and definition matter for contradictions."""
        a = check.Claim("x", "y", "synonyms", 0, 2)
        b = a._replace(kind="antonyms")
        c = check.Claim("y", "x", "antonyms", 1, 2)
        mixed = check.index(
            [
                a,
                a,
                b._replace(definition=3),
                c,
                a._replace(target=""),
                a._replace(target="x"),
            ]
        )
        self.assertEqual(mixed.labels, {("x", "y"): 3, ("y", "x"): 2})
        self.assertFalse(mixed.same)
        self.assertEqual(check.index([a, b, c]).same, {("x", "y")})

    def test_replay(self) -> None:
        """Re-read a specific field in a separate XML parse and catch a wrong item."""
        xml = f"""<mediawiki><page><title>x</title><id>123</id><ns>0</ns>
        <revision><id>456</id><text>{ROWS}</text></revision></page></mediawiki>"""
        (block,) = replay.pieces(BytesIO(xml.encode()))
        page = ET.fromstring(block)  # ruff: ignore[suspicious-xml-element-tree-usage] - fixed inline fixture
        link = scan.Link("x", "again", "synonyms", 123, 456, 6, 7, 2, "syn")
        replay.confirm(link, page)
        with self.assertRaises(ValueError):
            replay.confirm(link._replace(argument=3), page)
