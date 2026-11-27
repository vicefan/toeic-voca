# TOEIC 550+ VOCA 퀴즈

- `index.html` : 퀴즈 앱 (더블클릭으로 Chrome/Edge에서 열기, 단어 데이터 내장)
- `source/550_Voca_2026.pdf` : 원본 단어장 PDF
- `data/voca.json`, `voca.csv`, `voca.db` : 전처리 데이터 588단어 (id, day, section(LC/RC), word, meaning)
- `scripts/parse_voca.py` : PDF → data 전처리 (pdftotext 필요)
- `scripts/records_to_db.py` : 학습 기록 JSON → voca.db `attempts` 테이블
- `records/` : 앱 설정 탭에서 "새 기록 파일 만들기"로 `toeic_records.json`을 여기 만들면 자동 저장

> 원본 PDF(`source/`)는 저장소에 포함되지 않아요. 다시 전처리하려면 PDF를 `source/`에 넣고 `python scripts/parse_voca.py source/550_Voca_2026.pdf` 실행 후 결과를 `data/`로 옮기면 돼요.
