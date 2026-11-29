"""把 raw/reviews/rounds 下每一轮的报告和考核表转成可读文本，并抽取导师批注。

用法：python3 distill/extract.py
输出：distill/out/rounds/<轮次>/<学生>_<类型>.md（大纲+正文），distill/out/comments.md（所有批注及锚定原文）
.doc 需先用 LibreOffice 转成 docx：soffice --headless --convert-to docx --outdir <dir> <file.doc>
"""
import pathlib, re, subprocess, zipfile, html

ROOT = pathlib.Path(__file__).resolve().parent.parent
ROUNDS = ROOT / "raw/reviews/rounds"
CONV = ROOT / "raw/reviews/docx"
OUT = ROOT / "distill/out/rounds"
ORDER = ["040", "049", "055", "070", "076", "113", "143", "148"]
LABEL = {"040": "R0提交", "049": "A1批注", "055": "R1", "070": "R2", "076": "R3", "113": "R4", "143": "R5终交", "148": "A2批注"}
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def to_docx(p):
    if p.suffix == ".docx":
        return p
    dst = CONV / p.relative_to(ROUNDS).with_suffix(".docx")
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["soffice", "--headless", "--convert-to", "docx", "--outdir", str(dst.parent), str(p)], check=True, capture_output=True)
    return dst


def text_of(xml):
    return html.unescape("".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", xml)))


def parse(p):
    z = zipfile.ZipFile(p)
    doc = z.read("word/document.xml").decode()
    paras = re.findall(r"<w:p[ >].*?</w:p>", doc, re.S)
    lines, anchors, open_ = [], {}, set()
    for x in paras:
        t = text_of(x)
        style = re.search(r'<w:pStyle w:val="([^"]+)"', x)
        lvl = re.search(r'<w:outlineLvl w:val="(\d)"', x)
        is_head = bool(lvl) or (style and re.search(r"(?i)heading|标题|^[1-9]$", style.group(1)))
        for tok in re.finditer(r'<w:commentRangeStart w:id="(\d+)"|<w:commentRangeEnd w:id="(\d+)"|<w:t(?: [^>]*)?>([^<]*)</w:t>|<w:commentReference w:id="(\d+)"', x):
            s, e, txt, ref = tok.groups()
            if s: open_.add(s); anchors.setdefault(s, "")
            elif e: open_.discard(e)
            elif txt is not None:
                for i in open_: anchors[i] += html.unescape(txt)
            elif ref: anchors.setdefault(ref, anchors.get(ref, "") or t)
        if t.strip():
            lines.append(("## " if is_head else "") + t)
    comments = []
    if "word/comments.xml" in z.namelist():
        cx = z.read("word/comments.xml").decode()
        for m in re.finditer(r'<w:comment w:id="(\d+)"([^>]*)>(.*?)</w:comment>', cx, re.S):
            a = re.search(r'w:author="([^"]*)"', m.group(2))
            comments.append((a.group(1) if a else "?", anchors.get(m.group(1), "").strip(), text_of(re.sub(r"</w:p>", "\n", m.group(3))).strip()))
    return lines, comments


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    allc = ["# 导师批注汇总（按轮次 / 学生）\n", "> 锚定原文 = 批注框选中的文字（过长截断）。\n"]
    for rd in sorted(ROUNDS.iterdir()):
        key = rd.name.split("_")[1]
        if key not in LABEL:
            continue
        for f in sorted(rd.rglob("*.doc*")):
            if f.name.startswith("~$"):
                continue
            name = f.stem.replace("_硕士研究生文献", "_").replace("导考核表", "考核表")
            lines, comments = parse(to_docx(f))
            d = OUT / f"{key}_{LABEL[key]}"; d.mkdir(exist_ok=True)
            (d / f"{name}.md").write_text("\n".join(lines) + ("\n\n---\n## 批注\n" + "\n".join(f"- [{a}] 「{an[:200]}」→ {c}" for a, an, c in comments) if comments else "") + "\n")
            if comments:
                allc.append(f"\n## {LABEL[key]} · {name}\n")
                allc += [f"- [{a}] 「{an[:200]}」\n  → {c}" for a, an, c in comments]
    (ROOT / "distill/out/comments.md").write_text("\n".join(allc) + "\n")


if __name__ == "__main__":
    main()
