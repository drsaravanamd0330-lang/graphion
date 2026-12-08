"""Importer rules that need no Pandoc: parenthetical citations, labels inside
bold captions, bare reference numbers, repeated declaration headings."""
from studio.docx_import import _split_label_text, link_paren_cites
from studio.model import plain, text


def _rec(body_text, n_refs=5):
    return {"body": [{"t": "para", "c": [text(body_text)]}], "figures": [], "tables": [], "abstract": {"sections": []},
            "declarations": {}, "footnotes": [], "flags": [],
            "references": [{"id": f"ref{k}", "label": str(k)} for k in range(1, n_refs + 1)]}


def test_parenthetical_citations_link_only_when_every_number_is_a_reference():
    rec = _rec("Shown before (1, 2) and later (3-5). In 2018 (2018) and (n = 3) and (2, 9) stay text.")
    assert link_paren_cites(rec) == 2
    nodes = rec["body"][0]["c"]
    cites = [n for n in nodes if n["t"] == "cite"]
    assert [c["refs"] for c in cites] == [["ref1", "ref2"], ["ref3", "ref4", "ref5"]]
    assert plain([n for n in nodes if n["t"] == "text"]).count("(2018)") == 1
    assert "(2, 9)" in plain(nodes)                 # 9 is not in the list, so the group is left alone
    assert any(f["code"] == "cite-paren" for f in rec["flags"])


def test_parenthetical_citations_are_not_read_when_the_text_already_cites():
    rec = _rec("x (1)")
    rec["body"].append({"t": "para", "c": [{"t": "cite", "refs": ["ref2"]}]})
    assert link_paren_cites(rec) == 0


def test_label_inside_a_bold_caption_is_taken_out():
    label, cap = _split_label_text([{"t": "strong", "c": [text("Table 1. Performance of the models.")]}])
    assert label == "Table 1"
    assert cap == [{"t": "strong", "c": [text("Performance of the models.")]}]
    label, cap = _split_label_text([text("Figure 8f. Component matrix.")])
    assert label == "Figure 8f" and plain(cap) == "Component matrix."
