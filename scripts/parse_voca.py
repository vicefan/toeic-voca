"""550_Voca_2026.pdf -> voca.json / voca.csv / voca.db 전처리 스크립트.

PDF 구조: Day마다 3쪽 (단어장 / 뜻 쓰기 / 영어 쓰기), 단어장 쪽만 파싱.
각 줄: "⃞ 영단어   뜻   ⃞ 영단어   뜻" (LC | RC 2단)
사용법: python parse_voca.py 550_Voca_2026.pdf
"""
import csv, json, re, sqlite3, subprocess, sys
from pathlib import Path

BOX = "⃞"  # ⃞


def page_text(pdf, p):
    return subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), "-layout", pdf, "-"],
                          capture_output=True, text=True, check=True).stdout


def parse_page(text):
    lines = text.splitlines()
    day = int(re.search(r"Day (\d+)", text).group(1))
    rc_col = next(l.index("RC UNIT") for l in lines if "RC UNIT" in l)
    words, last = [], {}
    for line in lines:
        if "UNIT" in line or "VOCA" in line or not line.strip():
            continue
        if BOX not in line:
            # 줄바꿈된 뜻 이어 붙이기 (왼쪽/오른쪽 단 판단)
            if line.strip().isdigit():
                continue
            side = "RC" if len(line) - len(line.lstrip()) >= rc_col - 2 else "LC"
            if side in last:
                last[side]["meaning"] += " " + line.strip()
            continue
        for m in re.finditer(BOX + r"\s*(.+?)(?=\s*" + BOX + r"|$)", line):
            seg = m.group(1).rstrip()
            parts = re.split(r"\s{2,}", seg, maxsplit=1)
            if len(parts) == 1:  # 영단어와 뜻 사이 공백이 1칸인 경우
                mm = re.match(r"([A-Za-z][A-Za-z0-9'’\-./ ]*?)\s+([^A-Za-z].*)$", seg)
                if mm:
                    parts = [mm.group(1), mm.group(2)]
            side = "RC" if m.start() >= rc_col - 2 else "LC"
            w = {"day": day, "section": side, "word": parts[0].strip(),
                 "meaning": parts[1].strip() if len(parts) > 1 else ""}
            words.append(w)
            last[side] = w
    # 페이지 내 순서: LC 전부 → RC 전부
    lc = [w for w in words if w["section"] == "LC"]
    rc = [w for w in words if w["section"] == "RC"]
    return lc + rc


def main(pdf):
    n_pages = int(re.search(r"Pages:\s+(\d+)",
                  subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout).group(1))
    allw = []
    for p in range(1, n_pages + 1, 3):
        allw += parse_page(page_text(pdf, p))
    for i, w in enumerate(allw, 1):
        w["id"] = i
    out = Path(pdf).parent
    cols = ["id", "day", "section", "word", "meaning"]
    allw = [{k: w[k] for k in cols} for w in allw]
    (out / "voca.json").write_text(json.dumps(allw, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(out / "voca.csv", "w", newline="", encoding="utf-8-sig") as f:
        wr = csv.DictWriter(f, fieldnames=cols); wr.writeheader(); wr.writerows(allw)
    db = out / "voca.db"
    if db.exists(): db.unlink()
    con = sqlite3.connect(db)
    con.execute("CREATE TABLE words(id INTEGER PRIMARY KEY, day INTEGER, section TEXT, word TEXT, meaning TEXT)")
    con.executemany("INSERT INTO words VALUES(:id,:day,:section,:word,:meaning)", allw)
    con.commit(); con.close()
    return allw


if __name__ == "__main__":
    ws = main(sys.argv[1] if len(sys.argv) > 1 else "550_Voca_2026.pdf")
    from collections import Counter
    print(len(ws), Counter((w["day"], w["section"]) for w in ws))
    print([w for w in ws if not w["meaning"]])
