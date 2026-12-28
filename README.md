# ko-phrase

> 파이썬 한국어 랜덤 구절 생성 라이브러리


## 데이터 빌드

`kaikki.org` 한국어 품사별 jsonl 파일과 `ban.json` 차단 규칙을 바탕으로 `words.json`을 생성합니다.  

- **기본 실행**
  ```bash
  uv run python ./scripts/build_words.py
  ```

- 상세 지정 실행
  ```bash
  uv run python ./scripts/build_words.py \
    --output ./src/ko_phrase/data/words.json \
    --raw-dir ./data/raw \
    --ban-file ./data/ban.json \
    --word-types adv noun adnomial_verb
  ```
  > 옵션 전체 목록은 `uv run python ./script/build_words.py --help`을 실행하여 확인할 수 있습니다.


## 라이선스

- **코드**: [LICENSE](./LICENSE)
- **단어 데이터**: [data/raw/LICENSE.md](./data/raw/LICENSE.md)
