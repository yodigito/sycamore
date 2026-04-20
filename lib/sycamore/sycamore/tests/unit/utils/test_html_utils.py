import base64

from sycamore.data import Element, TableElement
from sycamore.data.element import ImageElement
from sycamore.data.table import Table, TableCell
from sycamore.utils.html_utils import element_to_html


def mk_elem(type: str, text: str = "Hello world") -> Element:
    return Element({"type": type, "text_representation": text, "properties": {}})


# ---------------------------------------------------------------------------
# Text-based element types
# ---------------------------------------------------------------------------


def test_text_element():
    elem = mk_elem("Text", "Hello world")
    assert element_to_html(elem) == "<p>Hello world</p>"


def test_title_element():
    elem = mk_elem("Title", "My Title")
    assert element_to_html(elem) == "<h1>My Title</h1>"


def test_section_header():
    elem = mk_elem("Section-header", "My Section")
    assert element_to_html(elem) == "<h2>My Section</h2>"


def test_page_header():
    elem = mk_elem("Page-header", "Header text")
    assert element_to_html(elem) == "<header>Header text</header>"


def test_page_footer():
    elem = mk_elem("Page-footer", "Footer text")
    assert element_to_html(elem) == "<footer>Footer text</footer>"


def test_caption():
    elem = mk_elem("Caption", "Figure 1")
    assert element_to_html(elem) == "<figcaption>Figure 1</figcaption>"


def test_footnote():
    elem = mk_elem("Footnote", "Footnote text")
    assert element_to_html(elem) == '<aside class="footnote">Footnote text</aside>'


def test_list_item():
    elem = mk_elem("List-item", "Item 1")
    assert element_to_html(elem) == "<li>Item 1</li>"


def test_formula():
    elem = mk_elem("Formula", "E = mc^2")
    assert element_to_html(elem) == '<span class="formula">E = mc^2</span>'


def test_unknown_type():
    elem = mk_elem("custom-type", "Some text")
    assert element_to_html(elem) == '<div class="custom-type">Some text</div>'


# ---------------------------------------------------------------------------
# HTML escaping (security)
# ---------------------------------------------------------------------------


def test_html_escaping_in_text():
    elem = mk_elem("Text", "<b>Bold</b> & 'quotes'")
    result = element_to_html(elem)
    assert "<b>" not in result
    assert "&lt;b&gt;" in result
    assert "&amp;" in result


def test_html_escaping_in_unknown_type():
    # type itself could contain chars that need escaping if injected
    elem = mk_elem("Text", '"double"')
    result = element_to_html(elem)
    assert '"double"' not in result
    assert "&quot;double&quot;" in result


# ---------------------------------------------------------------------------
# Edge cases
# ---------------------------------------------------------------------------


def test_empty_text():
    elem = mk_elem("Text", "")
    assert element_to_html(elem) == "<p></p>"


def test_none_type_defaults_to_paragraph():
    elem = Element({"text_representation": "Some text", "properties": {}})
    result = element_to_html(elem)
    assert result == "<p>Some text</p>"


def test_type_case_insensitive():
    upper = mk_elem("TITLE", "My Title")
    mixed = mk_elem("Title", "My Title")
    lower = mk_elem("title", "My Title")
    assert element_to_html(upper) == element_to_html(mixed) == element_to_html(lower) == "<h1>My Title</h1>"


# ---------------------------------------------------------------------------
# Table elements
# ---------------------------------------------------------------------------


def _make_table() -> Table:
    cells = [
        TableCell("H1", [0], [0], is_header=True),
        TableCell("H2", [0], [1], is_header=True),
        TableCell("A", [1], [0]),
        TableCell("B", [1], [1]),
    ]
    return Table(cells)


def test_table_element_with_table():
    table = _make_table()
    elem = TableElement({"type": "table", "properties": {}}, table=table)
    result = element_to_html(elem)
    assert "<table" in result
    assert "H1" in result
    assert "H2" in result
    assert "A" in result


def test_table_element_without_table_object():
    # Falls back to a plain div with text_representation
    elem = Element({"type": "table", "text_representation": "col1,col2", "properties": {}})
    result = element_to_html(elem)
    assert result == '<div class="table">col1,col2</div>'


# ---------------------------------------------------------------------------
# Image elements
# ---------------------------------------------------------------------------


def test_image_element_with_binary_and_format():
    img_bytes = b"\x89PNG\r\n\x1a\n"  # minimal PNG-like bytes
    b64_expected = base64.b64encode(img_bytes).decode("ascii")
    elem = ImageElement(
        {"type": "Image", "properties": {"image_format": "PNG", "image_size": None, "image_mode": None}},
        image_format="PNG",
        image_size=(10, 10),
        image_mode="RGB",
    )
    elem.binary_representation = img_bytes
    result = element_to_html(elem)
    assert f'src="data:image/png;base64,{b64_expected}"' in result
    assert result.startswith("<img ")


def test_image_element_without_binary():
    elem = ImageElement({"type": "Image", "properties": {}})
    result = element_to_html(elem)
    assert result == "<img />"


def test_image_element_defaults_format_to_png():
    img_bytes = b"\xff\xd8\xff"  # minimal JPEG-like bytes
    elem = ImageElement(
        {"type": "Image", "properties": {"image_format": None, "image_size": None, "image_mode": None}},
    )
    elem.binary_representation = img_bytes
    result = element_to_html(elem)
    assert "data:image/png;base64," in result


# ---------------------------------------------------------------------------
# Integration: html_representation is set on Element after round-trip
# ---------------------------------------------------------------------------


def test_html_representation_property_roundtrip():
    elem = mk_elem("Title", "My Title")
    elem.html_representation = element_to_html(elem)
    assert elem.html_representation == "<h1>My Title</h1>"
    # Also present in underlying data dict
    assert elem.data["html_representation"] == "<h1>My Title</h1>"
