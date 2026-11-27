"""records/toeic_records.json (앱 기록 파일) -> data/voca.db 의 attempts 테이블로 적재.

사용법 (toeic 폴더에서): python scripts/records_to_db.py
SQL 예시:
  SELECT w.day, w.word, w.meaning, COUNT(*) AS wrong
  FROM attempts a JOIN words w ON w.id = a.word_id
  WHERE a.correct = 0 GROUP BY a.word_id ORDER BY wrong DESC;
"""
import json, sqlite3, sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
rec = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "records" / "toeic_records.json"
db = root / "data" / "voca.db"

S = json.loads(rec.read_text(encoding="utf-8"))
con = sqlite3.connect(db)
con.executescript("""
DROP TABLE IF EXISTS attempts;
CREATE TABLE attempts(
  session_id TEXT, ts INTEGER, mode TEXT, qtype TEXT,
  word_id INTEGER, day INTEGER, day_round INTEGER, mode_round INTEGER,
  correct INTEGER, my_answer TEXT);
""")
day_of = dict(con.execute("SELECT id, day FROM words"))
rows = []
for s in S["sessions"]:
    for wid, ok, given in s["res"]:
        d = day_of.get(wid)
        rows.append((s["id"], s["ts"], s["mode"], s["qtype"], wid, d,
                     (s.get("dayRounds") or {}).get(str(d)), s.get("round"), ok, given))
con.executemany("INSERT INTO attempts VALUES (?,?,?,?,?,?,?,?,?,?)", rows)
con.commit()
print(f"{len(S['sessions'])}개 회차, {len(rows)}개 풀이를 {db} 에 저장했어요.")
