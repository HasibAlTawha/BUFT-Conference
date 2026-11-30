import hashlib
import html
import html.entities
import json
import re
import zipfile
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

STATE_DIR = Path(__file__).resolve().parent
DOCX_PATH = Path(r"E:\Research\Project E\AMR_Garment_Sewing_Research_Project.docx")
REFS_TXT = Path(r"C:\Users\hasib\.gemini\antigravity\brain\61d889d8-8c8e-458e-81da-e307317f1e45\scratch\.agents\teamwork\teamwork_explorer_survey_1\References_Research_Papers.txt")

MAX_CHUNK_BYTES = 22000

ALLOWED_TAGS = {
    "h1", "h2", "h3", "p", "b", "i", "sub", "sup",
    "ul", "ol", "li", "table", "thead", "tbody", "tr", "th", "td",
}
STYLED_TAGS = {"h1", "h2", "h3", "p", "ul", "ol", "li", "table", "th", "td"}


class StrictTagValidator(HTMLParser):
    def __init__(self, chunk_id):
        super().__init__(convert_charrefs=False)
        self.chunk_id = chunk_id
        self.stack = []
        self.errors = []

    def handle_starttag(self, tag, attrs):
        if tag not in ALLOWED_TAGS:
            self.errors.append(f"{self.chunk_id}: forbidden tag <{tag}>")
        attr_dict = dict(attrs)
        if tag in STYLED_TAGS:
            style = attr_dict.get("style", "")
            if "Times New Roman" not in style:
                self.errors.append(f"{self.chunk_id}: <{tag}> missing Times New Roman in style")
            if tag == "table" and "border-collapse:collapse" not in style.replace(" ", ""):
                self.errors.append(f"{self.chunk_id}: <table> missing border-collapse:collapse")
        self.stack.append(tag)

    def handle_endtag(self, tag):
        if not self.stack:
            self.errors.append(f"{self.chunk_id}: unexpected closing </{tag}>")
            return
        top = self.stack.pop()
        if top != tag:
            self.errors.append(f"{self.chunk_id}: mismatched </{tag}> (expected </{top}>)")

    def handle_startendtag(self, tag, attrs):
        self.errors.append(f"{self.chunk_id}: self-closing tag <{tag}/> not allowed")

    def handle_data(self, data):
        if "&" in data:
            pos = data.index("&")
            snippet = data[max(0, pos - 20):min(len(data), pos + 25)]
            self.errors.append(f"{self.chunk_id}: unescaped bare '&' in HTML text node near {snippet!r}")

    def handle_entityref(self, name):
        if f"{name};" not in html.entities.html5:
            self.errors.append(f"{self.chunk_id}: unknown HTML entity &{name};")

    def handle_charref(self, name):
        try:
            val = int(name[1:], 16) if name.lower().startswith("x") else int(name)
            if not (0 < val <= 0x10FFFF):
                self.errors.append(f"{self.chunk_id}: invalid charref &#{name};")
        except ValueError:
            self.errors.append(f"{self.chunk_id}: malformed charref &#{name};")


class TableExtractor(HTMLParser):
    """Extract all HTML tables as list of rows of cell plain-text."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables = []
        self._cur_tbl = None
        self._cur_row = None
        self._cur_cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self._cur_tbl = []
        elif tag == "tr" and self._cur_tbl is not None:
            self._cur_row = []
        elif tag in ("th", "td") and self._cur_row is not None:
            self._cur_cell = []
        elif tag == "sub" and self._cur_cell is not None:
            self._cur_cell.append("_")

    def handle_endtag(self, tag):
        if tag in ("th", "td") and self._cur_cell is not None:
            self._cur_row.append("".join(self._cur_cell).strip())
            self._cur_cell = None
        elif tag == "tr" and self._cur_row is not None:
            self._cur_tbl.append(self._cur_row)
            self._cur_row = None
        elif tag == "table" and self._cur_tbl is not None:
            self.tables.append(self._cur_tbl)
            self._cur_tbl = None

    def handle_data(self, data):
        if self._cur_cell is not None:
            self._cur_cell.append(data)


def build_cf_html(fragment_html: str) -> bytes:
    prefix = "<html><body><!--StartFragment-->"
    suffix = "<!--EndFragment--></body></html>"
    full_body = (prefix + fragment_html + suffix).encode("utf-8")
    header_tmpl = (
        "Version:0.9\r\n"
        "StartHTML:{:010d}\r\n"
        "EndHTML:{:010d}\r\n"
        "StartFragment:{:010d}\r\n"
        "EndFragment:{:010d}\r\n"
    )
    dummy = header_tmpl.format(0, 0, 0, 0).encode("utf-8")
    start_html = len(dummy)
    start_frag = start_html + len(prefix.encode("utf-8"))
    end_frag = start_frag + len(fragment_html.encode("utf-8"))
    end_html = start_html + len(full_body)
    header = header_tmpl.format(start_html, end_html, start_frag, end_frag).encode("utf-8")
    assert len(header) == len(dummy)
    return header + full_body


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip())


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
    first_order = []
    seen = set()
    for c in cited_seq:
        if c not in seen:
            seen.add(c)
            first_order.append(c)
    return seen, first_order


def run_checks():
    manifest_path = STATE_DIR / "chunks_manifest.json"
    md_path = STATE_DIR / "manuscript_full.md"
    trace_path = STATE_DIR / "citation_traceability_map.md"
    assert manifest_path.exists(), "Missing chunks_manifest.json"
    assert md_path.exists(), "Missing manuscript_full.md"
    assert trace_path.exists(), "Missing citation_traceability_map.md"

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    chunks = manifest["chunks"]
    assert manifest["total_chunks"] == len(chunks) and len(chunks) > 0

    all_html_parts = []
    seen_tbl_nums = []
    seen_fig_nums = []
    seen_cont_tbls = []

    # Check 1, 2, 3, 4: Manifest, <=22KB ceiling, Tag Allowlist/Balance, Bare '&', Typography, CF_HTML
    for expected_idx, entry in enumerate(chunks, 1):
        assert entry["index"] == expected_idx, f"Non-contiguous index {entry['index']}"
        assert entry.get("sections_covered"), f"{entry['id']} empty sections_covered"
        cfile = STATE_DIR / entry["file"]
        assert cfile.exists(), f"Missing {cfile}"
        raw = cfile.read_bytes()
        assert len(raw) == entry["bytes_utf8"], f"{entry['id']} byte mismatch"
        assert len(raw) <= MAX_CHUNK_BYTES, f"{entry['id']} exceeds {MAX_CHUNK_BYTES} B ({len(raw)})"
        assert hashlib.sha256(raw).hexdigest() == entry["sha256"], f"{entry['id']} SHA-256 mismatch"

        text_html = raw.decode("utf-8")
        all_html_parts.append(text_html)

        parser = StrictTagValidator(entry["id"])
        parser.feed(text_html)
        parser.close()
        assert not parser.errors, f"HTML errors: {parser.errors[:5]}"
        assert not parser.stack, f"{entry['id']} unclosed tags: {parser.stack}"

        # CF_HTML dry run
        cf = build_cf_html(text_html)
        m_sf = re.search(rb"StartFragment:(\d+)", cf)
        m_ef = re.search(rb"EndFragment:(\d+)", cf)
        m_sh = re.search(rb"StartHTML:(\d+)", cf)
        m_eh = re.search(rb"EndHTML:(\d+)", cf)
        sf, ef = int(m_sf.group(1)), int(m_ef.group(1))
        sh, eh = int(m_sh.group(1)), int(m_eh.group(1))
        assert cf[sf:ef].decode("utf-8") == text_html, f"{entry['id']} CF_HTML fragment drift"
        assert cf[sh:eh].startswith(b"<html><body><!--StartFragment-->"), f"{entry['id']} CF_HTML StartHTML drift"
        assert cf[sh:eh].endswith(b"<!--EndFragment--></body></html>"), f"{entry['id']} CF_HTML EndHTML drift"

        # Table numbers inside chunk vs manifest
        cap_ps = re.findall(r'<p style="font-family:\'Times New Roman\',serif;font-size:10\.5pt;font-weight:bold;color:#222222;margin:8pt 0 4pt 0[^"]*">(.*?)</p>', text_html)
        chunk_tbl_caps = []
        chunk_cont_caps = []
        for cp in cap_ps:
            plain_cp = html.unescape(re.sub(r"<[^>]+>", "", cp))
            m_t = re.match(r"Table (\d+)\.", plain_cp)
            m_c = re.match(r"Table (\d+) \(continued\)\.", plain_cp)
            if m_t:
                chunk_tbl_caps.append(int(m_t.group(1)))
            elif m_c:
                chunk_cont_caps.append(int(m_c.group(1)))
        assert chunk_tbl_caps == entry["table_numbers"], f"{entry['id']} table_numbers mismatch: {chunk_tbl_caps} vs {entry['table_numbers']}"
        if chunk_cont_caps:
            assert chunk_cont_caps == [entry.get("continues_table")], f"{entry['id']} continues_table mismatch"
            seen_cont_tbls.extend(chunk_cont_caps)
        else:
            assert entry.get("continues_table") is None, f"{entry['id']} unexpected continues_table"
        seen_tbl_nums.extend(chunk_tbl_caps)

        # Figure caption & image check
        fig_ps = re.findall(r'<p style="font-family:\'Times New Roman\',serif;font-size:10\.5pt;font-weight:bold;color:#222222;margin:4pt 0 8pt 0[^"]*">(.*?)</p>', text_html)
        if fig_ps:
            fm = re.match(r"Figure (\d+)\.", html.unescape(re.sub(r"<[^>]+>", "", fig_ps[0])))
            assert fm, f"{entry['id']} malformed figure caption"
            fnum = int(fm.group(1))
            seen_fig_nums.append(fnum)
            assert entry["insert_image_before_chunk"] == f"figures/fig_0{fnum}.png", f"{entry['id']} wrong insert_image_before_chunk"
            assert text_html.startswith("<p style=\"font-family:'Times New Roman',serif;font-size:10.5pt;font-weight:bold;color:#222222;margin:4pt 0 8pt 0"), f"{entry['id']} Figure {fnum} caption not at start of chunk"
        else:
            assert entry["insert_image_before_chunk"] is None, f"{entry['id']} unexpected insert_image_before_chunk"

    print(f"Check 1-4 PASS: Manifest, SHA-256, <={MAX_CHUNK_BYTES}B, Tag Allowlist/Balance, Zero Bare '&', Times New Roman, CF_HTML dry-run.")

    full_html = "".join(all_html_parts)
    full_plain = html.unescape(re.sub(r"<[^>]+>", " ", full_html))
    full_md = md_path.read_text(encoding="utf-8")

    # Check 5: Zero Placeholders / Forbidden Strings & Markdown Bold/Italic Sanity
    forbidden = [
        r"\[to be completed", r"\btbd\b", r"\bplaceholder\b", r"lorem ipsum",
        r"insert figure", r"\btodo\b", r"authors to confirm",
        r"research project report", r"<!--",
    ]
    for pat in forbidden:
        assert not re.search(pat, full_html, re.IGNORECASE), f"Forbidden pattern '{pat}' found in HTML!"
        assert not re.search(pat, full_md, re.IGNORECASE), f"Forbidden pattern '{pat}' found in MD!"
    assert not re.search(r"\*{3,}", full_md), "Malformed '***' or '****' delimiter found in manuscript_full.md!"
    for line_no, line in enumerate(full_md.splitlines(), 1):
        assert line.count("**") % 2 == 0, f"Unbalanced '**' in manuscript_full.md line {line_no}: {line}"
    print("Check 5 PASS: Zero placeholders, zero forbidden strings, and valid Markdown bold/italic syntax.")

    # Check 6: Bijective IEEE [1]-[33] & strictly monotonic first appearance & DOIs in BOTH MD and HTML
    sec1_pos = full_md.index("# 1. Introduction")
    decl_pos = full_md.index("# Declarations")
    refs_pos = full_md.index("# References")
    appa_pos = full_md.index("# Appendix A.")

    body_md = full_md[sec1_pos:decl_pos]
    refs_md = full_md[refs_pos:appa_pos]

    seen_md, first_md = extract_citations_in_order(body_md)
    assert seen_md == set(range(1, 34)), f"MD body citations mismatch 1..33: missing={set(range(1,34))-seen_md}, extra={seen_md-set(range(1,34))}"
    assert first_md == list(range(1, 34)), f"MD non-monotonic first appearance! Got: {first_md}"

    # Direct HTML body citation check (chunks/chunk_*.html)
    h_sec1_pos = full_html.index(">1. Introduction</h1>")
    h_decl_pos = full_html.index(">Declarations</h1>")
    h_refs_pos = full_html.index(">References</h1>")
    h_appa_pos = full_html.index(">Appendix A.")
    body_html_plain = html.unescape(re.sub(r"<[^>]+>", " ", full_html[h_sec1_pos:h_decl_pos]))
    seen_html, first_html = extract_citations_in_order(body_html_plain)
    assert seen_html == set(range(1, 34)), f"HTML body citations mismatch 1..33: missing={set(range(1,34))-seen_html}, extra={seen_html-set(range(1,34))}"
    assert first_html == list(range(1, 34)), f"HTML non-monotonic first appearance! Got: {first_html}"

    ref_lines_md = [line.strip() for line in refs_md.splitlines() if re.match(r"^\[\d+\]", line.strip())]
    ref_nums_md = [int(re.match(r"^\[(\d+)\]", l).group(1)) for l in ref_lines_md]
    assert ref_nums_md == list(range(1, 34)), f"MD References numbering mismatch: {ref_nums_md}"

    refs_html_slice = full_html[h_refs_pos:h_appa_pos]
    ref_ps_html = [
        norm(html.unescape(re.sub(r"<[^>]+>", "", p)))
        for p in re.findall(r"<p[^>]*>(.*?)</p>", refs_html_slice, flags=re.DOTALL)
    ]
    ref_lines_html = [p for p in ref_ps_html if re.match(r"^\[\d+\]", p)]
    ref_nums_html = [int(re.match(r"^\[(\d+)\]", l).group(1)) for l in ref_lines_html]
    assert ref_nums_html == list(range(1, 34)), f"HTML References numbering mismatch: {ref_nums_html}"
    assert [norm(re.sub(r"\*([^*]+)\*", r"\1", x)) for x in ref_lines_md] == ref_lines_html, "HTML vs MD References mismatch!"

    for l in ref_lines_md:
        assert "https://doi.org/" in l, f"Missing DOI in reference: {l}"

    # Verify all 14 DOIs from References_Research_Papers.txt appear in References
    archive_dois = re.findall(r"https://doi\.org/\S+", REFS_TXT.read_text(encoding="utf-8"))
    assert len(archive_dois) == 14
    for d in archive_dois:
        assert d in refs_md, f"Archive DOI {d} missing from References!"
    print("Check 6 PASS: Bijective [1]-[33], strictly monotonic [1..33] first appearance in BOTH MD & HTML, all 33 DOIs + 14 archive DOIs verified.")

    # Check 7: Verifiable PRISMA R2 & NR compliance + Kousi MAU baseline accuracy
    sec6_pos = full_md.index("# 6. PRISMA-Framework")
    sec7_pos = full_md.index("# 7. Methodology")
    sec6_md = full_md[sec6_pos:sec7_pos]
    for required in [
        "n = 14",
        "0 binary",
        "n = 19",
        "N = 33",
        "Not recorded in source archive (NR)",
        "Scopus and Web of Science were not searched",
        "302",
        "108",
        "Fatemi",
        "Jahan",
        "Morett",
        "2022",
        "65.05%",
        "86.87%",
        "296,463",
    ]:
        assert required in sec6_md, f"PRISMA Sec. 6 missing required item: {required}"
    assert "65.05%" in full_plain, "Kousi (minRC < 10, 1 box) MAU 65.05% missing from HTML!"
    print("Check 7 PASS: PRISMA 2020 R2 & NR compliance, Scopus/WoS disclosure, 302/108 disambiguation, and Kousi 65.05% MAU baseline verified.")

    # Check 8: Sequential Table 1-24 and Figure 1-7 + PNG match against DOCX
    assert seen_tbl_nums == list(range(1, 25)), f"Tables not sequential 1..24: {seen_tbl_nums}"
    assert seen_cont_tbls == [6], f"Unexpected continued tables: {seen_cont_tbls}"
    assert seen_fig_nums == list(range(1, 8)), f"Figures not sequential 1..7: {seen_fig_nums}"
    with zipfile.ZipFile(DOCX_PATH, "r") as z:
        for i in range(1, 8):
            expected_png = z.read(f"word/media/image{i}.png")
            actual_png = (STATE_DIR / "figures" / f"fig_0{i}.png").read_bytes()
            assert actual_png == expected_png, f"fig_0{i}.png byte mismatch with DOCX image{i}.png"
    print("Check 8 PASS: Sequential Table 1-24, Figure 1-7, and 100% PNG byte match with DOCX.")

    # Check 9: 100% cell-by-cell preservation of DOCX Tables 1 & 7-24 AND HTML-vs-MD parity across ALL Tables 1-24
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    with zipfile.ZipFile(DOCX_PATH, "r") as z:
        root = ET.fromstring(z.read("word/document.xml"))
    body = root.find("w:body", ns)

    def docx_tbl_rows(el):
        rows = []
        for tr in el.findall("w:tr", ns):
            row = []
            for tc in tr.findall("w:tc", ns):
                txt = " ".join("".join(t.text or "" for t in p.findall(".//w:t", ns)) for p in tc.findall("w:p", ns))
                row.append(norm(txt))
            rows.append(row)
        return rows

    orig_tbl_indices = [
        (1, 1, 45),
        (4, 7, 90), (5, 8, 93), (6, 9, 98), (7, 10, 105), (8, 11, 112), (9, 12, 119),
        (10, 13, 131), (11, 14, 136), (12, 15, 142), (13, 16, 150), (14, 17, 155),
        (15, 18, 162), (16, 19, 166), (17, 20, 180), (18, 21, 185),
        (19, 22, 251), (20, 23, 263), (21, 24, 266),
    ]

    # Extract all HTML tables (including Table 6 continued)
    html_tables_by_num = {}
    for entry in chunks:
        ch_html = (STATE_DIR / entry["file"]).read_text(encoding="utf-8")
        parts = re.split(r'(<table\b.*?</table>)', ch_html, flags=re.DOTALL)
        for idx in range(len(parts) - 1):
            if parts[idx + 1].startswith("<table"):
                caps = re.findall(r'<p style="font-family:\'Times New Roman\',serif;font-size:10\.5pt;font-weight:bold;color:#222222;margin:8pt 0 4pt 0[^"]*">(.*?)</p>', parts[idx])
                if caps:
                    cap_txt = html.unescape(re.sub(r"<[^>]+>", "", caps[-1]))
                    cm = re.match(r"Table (\d+)\.", cap_txt)
                    cc = re.match(r"Table (\d+) \(continued\)\.", cap_txt)
                    te = TableExtractor()
                    te.feed(parts[idx + 1])
                    if cm:
                        html_tables_by_num[int(cm.group(1))] = te.tables[0]
                    elif cc:
                        tnum = int(cc.group(1))
                        assert tnum in html_tables_by_num, f"Table {tnum} (continued) seen before Part 1!"
                        assert [norm(c) for c in html_tables_by_num[tnum][0]] == [norm(c) for c in te.tables[0][0]], f"Table {tnum} (continued) header mismatch!"
                        html_tables_by_num[tnum].extend(te.tables[0][1:])

    assert sorted(html_tables_by_num.keys()) == list(range(1, 25)), f"Missing HTML tables: {set(range(1,25)) - set(html_tables_by_num.keys())}"

    for old_num, new_num, xml_idx in orig_tbl_indices:
        docx_rows = docx_tbl_rows(body[xml_idx])
        html_rows = [[norm(c) for c in r] for r in html_tables_by_num[new_num]]
        assert len(docx_rows) == len(html_rows), f"Table {new_num} (orig {old_num}) row count mismatch: {len(docx_rows)} vs {len(html_rows)}"
        for r_i, (dr, hr) in enumerate(zip(docx_rows, html_rows)):
            assert len(dr) == len(hr), f"Table {new_num} row {r_i} col count mismatch"
            for c_i, (dc, hc) in enumerate(zip(dr, hr)):
                assert dc == hc, f"Table {new_num} (orig {old_num}) cell [{r_i},{c_i}] mismatch: {dc!r} != {hc!r}"

    # Parse ALL Tables 1-24 in manuscript_full.md
    md_tables_by_num = {}
    md_lines = full_md.splitlines()
    i = 0
    while i < len(md_lines):
        m_cap = re.match(r"^\*\*Table (\d+)\.", md_lines[i].strip())
        if m_cap:
            tnum = int(m_cap.group(1))
            j = i + 1
            while j < len(md_lines) and not md_lines[j].strip().startswith("|"):
                j += 1
            trows = []
            while j < len(md_lines) and md_lines[j].strip().startswith("|"):
                cells = [norm(c.replace("\\|", "|")) for c in md_lines[j].strip().strip("|").split("|")]
                if not all(set(c) <= set("-") for c in cells):
                    trows.append(cells)
                j += 1
            md_tables_by_num[tnum] = trows
            i = j
        else:
            i += 1

    assert sorted(md_tables_by_num.keys()) == list(range(1, 25)), f"Missing MD tables: {set(range(1,25)) - set(md_tables_by_num.keys())}"

    # Verify DOCX XML vs MD for Table 1 & Tables 7-24
    for old_num, new_num, xml_idx in orig_tbl_indices:
        docx_rows = docx_tbl_rows(body[xml_idx])
        md_rows = md_tables_by_num[new_num]
        assert len(docx_rows) == len(md_rows), f"MD Table {new_num} row count mismatch"
        for r_i, (dr, mr) in enumerate(zip(docx_rows, md_rows)):
            assert dr == mr, f"MD Table {new_num} row {r_i} mismatch: {dr} != {mr}"

    # Verify HTML-vs-MD cell-by-cell parity for ALL Tables 1-24 (explicitly covering Tables 2-6 too!)
    for tnum in range(1, 25):
        html_rows = [[norm(c) for c in r] for r in html_tables_by_num[tnum]]
        md_rows = md_tables_by_num[tnum]
        assert len(html_rows) == len(md_rows), f"HTML vs MD Table {tnum} row count mismatch: {len(html_rows)} vs {len(md_rows)}"
        for r_i, (hr, mr) in enumerate(zip(html_rows, md_rows)):
            assert hr == mr, f"HTML vs MD Table {tnum} row {r_i} mismatch: {hr} != {mr}"

    # Verify key empirical anchors in Markdown & HTML
    for anchor in ["0.9920", "0.0233", "0.0024", "0.288", "0.145", "5602", "5620", "17.438", "20.060", "0.006", "1.833", "68,467", "0.6 m/s"]:
        assert anchor in full_md, f"Empirical anchor {anchor} missing from manuscript_full.md!"
        assert anchor in full_plain, f"Empirical anchor {anchor} missing from HTML chunks!"

    print("Check 9 PASS: 100% cell-by-cell preservation of DOCX Table 1 & Tables 7-24 AND HTML-vs-MD parity across ALL Tables 1-24 (incl. Tables 2-6).")
    # Check 10: Zero XML math/subscript conversion artifacts
    for pat in [r"\^FD", r"\^\^", r"c\*S", r"Ī\(1\)", r"p\^\s*d", r"T\^\s*out", r"p\^\s*cal"]:
        assert not re.search(pat, full_md), f"Math artifact {pat} found in manuscript_full.md!"
        assert not re.search(pat, full_html), f"Math artifact {pat} found in HTML chunks!"
    print("Check 10 PASS: Zero XML math/subscript conversion artifacts in HTML & Markdown.")
    print("ALL 10 VALIDATION CHECKS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    run_checks()
