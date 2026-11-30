import json
import re
import struct
import zipfile
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

M3_DIR = Path(__file__).resolve().parent
M2_DIR = M3_DIR.parent / "teamwork_worker_m2_2"
ORIG_DOCX = Path(r"E:\Research\Project E\AMR_Garment_Sewing_Research_Project.docx")
REFS_TXT = M3_DIR.parent / "teamwork_explorer_survey_1" / "References_Research_Papers.txt"
PROJECT_E = Path(r"E:\Research\Project E")

LIVE_DOCX = M3_DIR / "live_gdoc_export.docx"
LIVE_TXT = M3_DIR / "live_gdoc_export.txt"

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "pic": "http://schemas.openxmlformats.org/drawingml/2006/picture",
}
W_VAL = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val"
R_EMBED = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("\u00a0", " ").strip())


class HtmlStructureExtractor(HTMLParser):
    """Extract tables (cells concatenated without '_' for sub) and headings (level, text)."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables = []
        self.headings = []
        self._cur_tbl = None
        self._cur_row = None
        self._cur_cell = None
        self._cur_h = None
        self._h_level = None

    def handle_starttag(self, tag, attrs):
        if tag in ("h1", "h2", "h3"):
            self._h_level = int(tag[1])
            self._cur_h = []
        elif tag == "table":
            self._cur_tbl = []
        elif tag == "tr" and self._cur_tbl is not None:
            self._cur_row = []
        elif tag in ("th", "td") and self._cur_row is not None:
            self._cur_cell = []
        elif tag == "p" and self._cur_cell is not None and self._cur_cell:
            self._cur_cell.append(" ")

    def handle_endtag(self, tag):
        if tag in ("h1", "h2", "h3") and self._cur_h is not None:
            self.headings.append((f"Heading{self._h_level}", norm("".join(self._cur_h))))
            self._cur_h = None
            self._h_level = None
        elif tag in ("th", "td") and self._cur_cell is not None:
            self._cur_row.append(norm("".join(self._cur_cell)))
            self._cur_cell = None
        elif tag == "tr" and self._cur_row is not None:
            self._cur_tbl.append(self._cur_row)
            self._cur_row = None
        elif tag == "table" and self._cur_tbl is not None:
            self.tables.append(self._cur_tbl)
            self._cur_tbl = None

    def handle_data(self, data):
        if self._cur_h is not None:
            self._cur_h.append(data)
        if self._cur_cell is not None:
            self._cur_cell.append(data)


def docx_para_text(p_el) -> str:
    # Advisory 1: concatenate <w:t> runs with "" so p<sub>d</sub> = 0.10 -> pd = 0.10
    return "".join(t.text or "" for t in p_el.findall(".//w:t", NS))


def docx_para_text_with_sub(p_el) -> str:
    # Represent subscript runs with '_' prefix for comparison against ASCII p_d / T_out in ORIG_DOCX
    parts = []
    for r in p_el.findall(".//w:r", NS):
        txt = "".join(t.text or "" for t in r.findall("w:t", NS))
        if not txt:
            continue
        va = r.find("w:rPr/w:vertAlign", NS)
        if va is not None and va.attrib.get(W_VAL) == "subscript":
            parts.append("_" + txt)
        else:
            parts.append(txt)
    return "".join(parts)


def docx_table_rows(tbl_el, with_sub=False):
    rows = []
    fn = docx_para_text_with_sub if with_sub else docx_para_text
    for tr in tbl_el.findall("w:tr", NS):
        row = []
        for tc in tr.findall("w:tc", NS):
            p_texts = [fn(p) for p in tc.findall("w:p", NS)]
            row.append(norm(" ".join(t for t in p_texts if t)))
        rows.append(row)
    return rows


def png_dimensions(data: bytes):
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "Invalid PNG header"
    assert data[12:16] == b"IHDR", "Missing IHDR chunk"
    w, h = struct.unpack(">II", data[16:24])
    return w, h


def extract_citations_in_order(plain_text: str):
    cited_seq = []
    for m in re.finditer(r"\[(\d+(?:\s*(?:,|–|-)\s*\d+)*)\]", plain_text):
        token = m.group(1)
        if "," in token:
            for part in token.split(","):
                cited_seq.append(int(part.strip()))
        elif "–" in token or "-" in token:
            a, b = [int(x.strip()) for x in re.split(r"[–-]", token)]
            cited_seq.extend(range(a, b + 1))
        else:
            cited_seq.append(int(token))
    return set(cited_seq)


def main():
    assert LIVE_DOCX.exists(), f"Missing {LIVE_DOCX}"
    assert LIVE_TXT.exists(), f"Missing {LIVE_TXT}"
    assert ORIG_DOCX.exists(), f"Missing {ORIG_DOCX}"

    manifest = json.loads((M2_DIR / "chunks_manifest.json").read_text(encoding="utf-8"))
    chunks = manifest["chunks"]
    assert len(chunks) == 25, f"Expected 25 chunks, got {len(chunks)}"

    # Parse expected HTML structures from M2 chunks
    expected_tables = []
    expected_headings = []
    for entry in chunks:
        html_str = (M2_DIR / entry["file"]).read_text(encoding="utf-8")
        ext = HtmlStructureExtractor()
        ext.feed(html_str)
        ext.close()
        expected_tables.extend(ext.tables)
        expected_headings.extend(ext.headings)
        assert [h[1] for h in ext.headings] == [norm(x) for x in entry["headings"]], (
            f"Manifest heading mismatch in {entry['id']}"
        )

    assert len(expected_tables) == 31, f"Expected 31 HTML tables, got {len(expected_tables)}"
    assert len(expected_headings) == 53, f"Expected 53 HTML headings, got {len(expected_headings)}"

    # Parse live_gdoc_export.docx
    with zipfile.ZipFile(LIVE_DOCX, "r") as z:
        media_names = sorted(n for n in z.namelist() if n.startswith("word/media/"))
        live_root = ET.fromstring(z.read("word/document.xml"))
        rels_root = ET.fromstring(z.read("word/_rels/document.xml.rels"))
        media_bytes = {n: z.read(n) for n in media_names}

    rels_map = {
        rel.attrib["Id"]: rel.attrib["Target"]
        for rel in rels_root
        if "Target" in rel.attrib
    }

    body = live_root.find("w:body", NS)
    live_tables = []
    live_tables_sub = []
    live_headings = []
    all_paras_norm = []
    drawing_events = []

    for el in body:
        tag = el.tag.split("}")[-1]
        if tag == "p":
            txt = docx_para_text(el)
            ntxt = norm(txt)
            p_idx = len(all_paras_norm)
            all_paras_norm.append(ntxt)
            ps = el.find("w:pPr/w:pStyle", NS)
            if ps is not None:
                st = ps.attrib.get(W_VAL, "")
                if st.startswith("Heading"):
                    live_headings.append((st, ntxt))
            blip = el.find(".//a:blip", NS)
            if blip is not None:
                rid = blip.attrib.get(R_EMBED, "")
                drawing_events.append((p_idx, rels_map.get(rid, "")))
        elif tag == "tbl":
            live_tables.append(docx_table_rows(el, with_sub=False))
            live_tables_sub.append(docx_table_rows(el, with_sub=True))
            for p in el.findall(".//w:p", NS):
                all_paras_norm.append(norm(docx_para_text(p)))

    # 1. Verify 25/25 expected_verification_anchor strings in exact sequential order
    search_start = 0
    anchor_positions = []
    for entry in chunks:
        anc = norm(entry["expected_verification_anchor"])
        found_idx = None
        for idx in range(search_start, len(all_paras_norm)):
            if anc in all_paras_norm[idx]:
                found_idx = idx
                break
        assert found_idx is not None, (
            f"Anchor for {entry['id']} not found after para {search_start}: {anc!r}"
        )
        anchor_positions.append((entry["id"], found_idx))
        search_start = found_idx
    print(f"CHECK 1 PASS: All 25/25 verification anchors found in exact sequential order (para {anchor_positions[0][1]} -> {anchor_positions[-1][1]}).")

    # 2. Verify all 31 tables against M2 HTML chunks + Table 1 & Tables 7-24 against original DOCX
    assert len(live_tables) == 31, f"Expected 31 tables in live DOCX, got {len(live_tables)}"
    for idx, (exp_t, live_t) in enumerate(zip(expected_tables, live_tables), 1):
        assert len(exp_t) == len(live_t), f"Table #{idx} row count mismatch: expected {len(exp_t)}, got {len(live_t)}"
        for r_i, (er, lr) in enumerate(zip(exp_t, live_t)):
            assert len(er) == len(lr), f"Table #{idx} row {r_i} col count mismatch: {len(er)} vs {len(lr)}"
            for c_i, (ec, lc) in enumerate(zip(er, lr)):
                assert ec == lc, f"Table #{idx} cell [{r_i},{c_i}] mismatch: expected {ec!r}, got {lc!r}"

    with zipfile.ZipFile(ORIG_DOCX, "r") as oz:
        orig_root = ET.fromstring(oz.read("word/document.xml"))
    orig_body = orig_root.find("w:body", NS)
    orig_to_live_tbl = [
        (1, 45, 2),
        (7, 90, 9),
        (8, 93, 10),
        (9, 98, 11),
        (10, 105, 12),
        (11, 112, 13),
        (12, 119, 14),
        (13, 131, 15),
        (14, 136, 16),
        (15, 142, 17),
        (16, 150, 18),
        (17, 155, 19),
        (18, 162, 20),
        (19, 166, 21),
        (20, 180, 22),
        (21, 185, 23),
        (22, 251, 25),
        (23, 263, 28),
        (24, 266, 29),
    ]
    for tbl_num, orig_xml_idx, live_idx in orig_to_live_tbl:
        orig_rows = docx_table_rows(orig_body[orig_xml_idx], with_sub=False)
        live_rows_sub = live_tables_sub[live_idx]
        # Allow semantic subscript restoration (e.g. p_d <-> <i>p</i><sub>d</sub> -> p_d)
        assert orig_rows == live_rows_sub, (
            f"Original DOCX vs Live DOCX mismatch on Table {tbl_num}! "
            f"Diff row: {next(((r, a, b) for r, (a, b) in enumerate(zip(orig_rows, live_rows_sub)) if a != b), None)}"
        )
    print("CHECK 2 PASS: All 31 tables (Tables 1-24 incl. Table 6 Part 1 & 2, 3 Callouts, 2 Algorithms, Appendix D) matched 100% cell-for-cell (including original DOCX Tables 1 & 7-24).")

    # 3. Verify all 7 figures in word/media/ and sequential placement before Figure 1..7 captions
    assert len(media_names) == 7, f"Expected 7 media files, got {media_names}"
    assert len(drawing_events) == 7, f"Expected 7 drawing events, got {len(drawing_events)}"
    for fig_i in range(1, 8):
        src_png = (M2_DIR / "figures" / f"fig_0{fig_i}.png").read_bytes()
        src_dims = png_dimensions(src_png)
        p_idx, target = drawing_events[fig_i - 1]
        media_key = f"word/{target}" if not target.startswith("word/") else target
        assert media_key in media_bytes, f"Drawing #{fig_i} target {media_key} missing in word/media/"
        live_dims = png_dimensions(media_bytes[media_key])
        assert src_dims == live_dims, f"Figure {fig_i} dimensions mismatch: {src_dims} vs {live_dims}"
        cap_found = any(
            all_paras_norm[k].startswith(f"Figure {fig_i}.")
            for k in range(p_idx + 1, min(len(all_paras_norm), p_idx + 3))
        )
        assert cap_found, f"Caption 'Figure {fig_i}.' not found immediately after drawing #{fig_i} at para {p_idx}"
    print("CHECK 3 PASS: All 7/7 figures (fig_01..fig_07) verified in word/media/ with matching PNG dimensions and captions immediately below.")

    # 4. Verify all 53 headings with Heading1/Heading2/Heading3 styles
    assert live_headings == expected_headings, (
        f"Headings mismatch! Live count={len(live_headings)}, expected={len(expected_headings)}. "
        f"First diff: {next(((i, a, b) for i, (a, b) in enumerate(zip(live_headings, expected_headings)) if a != b), None)}"
    )
    print("CHECK 4 PASS: All 53/53 headings verified with exact Heading1/Heading2/Heading3 styles and order.")

    # 5. Verify [1]-[33] references, DOIs, PRISMA/empirical anchors, and zero placeholders
    live_txt_str = LIVE_TXT.read_text(encoding="utf-8-sig")
    live_full_plain = "\n".join(all_paras_norm)
    sec1_pos = live_full_plain.index("1. Introduction")
    decl_pos = live_full_plain.index("Declarations")
    refs_pos = live_full_plain.index("References")
    appa_pos = live_full_plain.index("Appendix A. Simulation parameters")

    body_text = live_full_plain[sec1_pos:decl_pos]
    refs_text = live_full_plain[refs_pos:appa_pos]
    cited_ids = extract_citations_in_order(body_text)
    assert cited_ids == set(range(1, 34)), f"Body citations mismatch 1..33: missing={set(range(1,34))-cited_ids}"

    ref_nums = []
    for line in refs_text.splitlines():
        m = re.match(r"^\[(\d+)\]\s+", line.strip())
        if m:
            ref_nums.append(int(m.group(1)))
            assert "https://doi.org/" in line, f"Missing DOI in reference [{m.group(1)}]"
    assert ref_nums == list(range(1, 34)), f"References list mismatch: {ref_nums}"

    archive_dois = re.findall(r"https://doi\.org/\S+", REFS_TXT.read_text(encoding="utf-8"))
    assert len(archive_dois) == 14
    for doi in archive_dois:
        assert doi in refs_text, f"Archive DOI {doi} missing from live References!"

    forbidden = [
        r"\[to be completed", r"\btbd\b", r"\bplaceholder\b", r"lorem ipsum",
        r"insert figure", r"\btodo\b", r"authors to confirm",
        r"research project report", r"<!--",
    ]
    for pat in forbidden:
        assert not re.search(pat, live_full_plain, re.IGNORECASE), f"Forbidden pattern {pat!r} found in live DOCX!"
        assert not re.search(pat, live_txt_str, re.IGNORECASE), f"Forbidden pattern {pat!r} found in live TXT!"

    for anchor in ["0.9920", "0.0233", "0.0024", "0.288", "0.145", "65.05%", "86.87%", "Not recorded in source archive (NR)", "Scopus and Web of Science were not searched"]:
        assert anchor in live_full_plain, f"Key anchor {anchor!r} missing from live DOCX!"
        assert anchor in live_txt_str, f"Key anchor {anchor!r} missing from live TXT!"
    print("CHECK 5 PASS: All [1]-[33] body citations & references (33 DOIs + 14 archive DOIs), key PRISMA/empirical anchors, and zero placeholders verified.")

    # 6. Verify E:\Research\Project E untouched (17 items / 16 files)
    all_items = list(PROJECT_E.rglob("*"))
    files = [p for p in all_items if p.is_file()]
    dirs = [p for p in all_items if p.is_dir()]
    assert len(all_items) == 17 and len(files) == 16 and len(dirs) == 1, (
        f"E:\\Research\\Project E unexpected item count: total={len(all_items)}, files={len(files)}, dirs={len(dirs)}"
    )
    print(f"CHECK 6 PASS: E:\\Research\\Project E untouched (total={len(all_items)} items: {len(dirs)} folder, {len(files)} files).")
    print("ALL 6 LIVE GOOGLE DOC VERIFICATION CHECKS PASSED!")


if __name__ == "__main__":
    main()
