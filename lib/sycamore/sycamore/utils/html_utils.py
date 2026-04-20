import base64
from html import escape as html_escape
from pathlib import Path
from typing import TYPE_CHECKING

from sycamore.data import Document, Element, TableElement
from sycamore.data.document import DocumentPropertyTypes
from sycamore.data.element import ImageElement

if TYPE_CHECKING:
    pass


def element_to_html(element: Element) -> str:
    """
    Convert a single Element to its semantic HTML representation.

    Type mapping:
      Title            -> <h1>
      Section-header   -> <h2>
      Page-header      -> <header>
      Page-footer      -> <footer>
      Caption          -> <figcaption>
      Footnote         -> <aside class="footnote">
      List-item        -> <li>
      Formula          -> <span class="formula">
      Table            -> HTML table via Table.to_html()
      Image/Picture/Figure -> <img src="data:image/...;base64,...">
      Text (default)   -> <p>
      Unknown types    -> <div class="{type}">
    """
    elem_type = (element.type or "text").lower()

    if elem_type == "table":
        if isinstance(element, TableElement) and element.table is not None:
            return element.table.to_html(pretty=False)
        text = html_escape(element.text_representation or "")
        return f'<div class="table">{text}</div>'

    if elem_type in {"image", "picture", "figure"}:
        if isinstance(element, ImageElement) and element.binary_representation:
            img_format = (element.image_format or "png").lower()
            b64 = base64.b64encode(element.binary_representation).decode("ascii")
            return f'<img src="data:image/{img_format};base64,{b64}" />'
        return "<img />"

    text = html_escape(element.text_representation or "")

    if elem_type == "title":
        return f"<h1>{text}</h1>"
    elif elem_type == "section-header":
        return f"<h2>{text}</h2>"
    elif elem_type == "page-header":
        return f"<header>{text}</header>"
    elif elem_type == "page-footer":
        return f"<footer>{text}</footer>"
    elif elem_type == "caption":
        return f"<figcaption>{text}</figcaption>"
    elif elem_type == "footnote":
        return f'<aside class="footnote">{text}</aside>'
    elif elem_type == "list-item":
        return f"<li>{text}</li>"
    elif elem_type == "formula":
        return f'<span class="formula">{text}</span>'
    elif elem_type in {"text", "narrative_text", ""}:
        return f"<p>{text}</p>"
    else:
        safe_type = html_escape(elem_type)
        return f'<div class="{safe_type}">{text}</div>'


def to_html_tables(doc: Document) -> list[Document]:
    new_docs = []
    for table_num, e in enumerate(el for el in doc.elements if el.type == "table"):
        if not isinstance(e, TableElement) or e.table is None:
            raise ValueError(f"Unable to generate html string for element {e}")

        new_text = e.table.to_html(pretty=True, wrap_in_html=True)

        new_doc = Document(text_representation=new_text)

        new_doc.properties["path"] = doc.properties["path"]

        if DocumentPropertyTypes.PAGE_NUMBER in doc.properties:
            new_doc.properties[DocumentPropertyTypes.PAGE_NUMBER] = doc.properties[DocumentPropertyTypes.PAGE_NUMBER]
        new_doc.properties["table_num"] = table_num
        new_docs.append(new_doc)

    return new_docs


def html_table_filename_fn(doc: Document) -> str:
    path = Path(doc.properties["path"])
    base_name = ".".join(path.name.split(".")[0:-1])
    if "table_num" in doc.properties:
        suffix = doc.properties["table_num"]
    else:
        suffix = doc.doc_id
    return f"{base_name}_table_{suffix}.html"
