# ko-phrase

파이썬 한국어 랜덤 구절 생성 라이브러리  
네트워크 호출, 외부 런타임 의존 없이 내장된 `words.json` 데이터만으로 한국어 구절을 생성합니다.


## 설치

```bash
# uv를 사용하는 경우
uv add ko-phrase

# pip를 사용하는 경우
pip install ko-phrase
```


## 실행

### Python 실행

- **기본 실행**
  ```python
  from ko_phrase import ko_phrase, ko_phrases

  print(ko_phrase())
  # 출력 예시: 바야흐르-엉뚱하고-집중하는-요거트

  print(ko_phrase(hex_len=8, separator=" "))
  # 출력 예시: 조금씩 측은하고 필름이 끊기는 베트남메기 2b129cdc

  print(list(ko_phrases(4)))
  # 출력 예시: ["단숨에-평가되고-오달진-예행연습", "대개-훈계하고-둔갑하는-기둥", "일찍-낭창대고-불지르는-프로그래밍", "이리-달고-읽히는-둔덕"]
  ```


- **상세 지정 실행**
  ```python
  from ko_phrase import ko_phrase, ko_phrases

  phrase = ko_phrase(
      has_adv=False,       # 부사 포함 여부(기본값: True)
      mod_count=3,         # 수식어 개수(기본값: 2)
      mod_kinds=("adj",),  # 수식어 종류 (기본값: ("adj", "verb"))
      hex_len=0,           # 16진수 난수 구분자 길이(기본값: 0)
      separator=" ",       # 단어 구분 문자(기본값: "-")
      seed=918,            # 구절 생성에 사용할 시드값(기본값: None)
  )
  print(phrase)
  ```
  `ko_phrases(count, words=None, *, has_adv=True, mod_count=2, mod_kinds=("adj", "verb"), hex_len=0, separator="-", seed=None)` — `ko_phrase()`와 `count`를 제외한 동일한 옵션을 받으며 구절을 `Iterator[str]`로 생성합니다.


### 커스텀 단어 사전 사용

내장 `words.json` 대신 원하는 단어 사전을 사용할 수 있습니다.

```python
from ko_phrase import ko_phrase

custom_words = {
    "adv": ["아주", "조용히"],
    "conjunctive_adj": ["푸르고"],
    "adnomial_adj": ["맑은"],
    "noun": ["하늘", "바다"],
}

print(ko_phrase(custom_words, mod_kinds=("adj",)))
```


### CLI 실행

- **기본 실행**
  ```bash
  # uv를 사용하는 경우
  uvx ko-phrase

  # pip를 사용하는 경우
  python -m ko_phrase
  ```
  > **출력 예시**: 이렇게-속상하고-간청하는-궁예

- **상세 지정 실행**
  ```bash
  # uv를 사용하는 경우
  uvx ko-phrase \
    --count 4 \
    --has-adv \
    --mod-count 2 \
    --mod-kinds adj verb \
    --hex-len 8 \
    --seed 1000
  
  # pip를 사용하는 경우
  python -m ko_phrase \
    --count 4 \
    --has-adv \
    --mod-count 2 \
    --mod-kinds adj verb \
    --hex-len 8 \
    --seed 1000
  ```
  > **출력 예시**:  
    더욱더-복붙하고-쇼핑하는-숙어집-06eb6225  
    매사-굴고-꺾어지는-시베리아잎갈나무-31fb0384  
    그대로-최대화하고-객혈하는-경복궁-49f0c3a5  
    죄다-내키고-붐비는-토스터-368dc251  

### CLI 실행 옵션

| 옵션 | 설명 | 타입 | 기본값 |
| :--- | :--- | :--- | :--- |
| `-n`, `--count` | 생성할 구절 개수 | `int` | `1` |
| `--has-adv`, `--no-has-adv` | 구절에 부사를 포함할지 결정하는 값 | `bool` | `True` |
| `--mod-count` | 구절에 포함할 수식어 개수 | `int` | `2` |
| `--mod-kinds` | 구절에 포함할 수식어 종류 | `collection[str]` | `("adj", "verb")` |
| `--hex-len` | 구절에 포함할 16진수 난수 구분자 길이 | `int` | `0` |
| `--separator` | 구절 내에서 단어와 단어 사이를 구분할 때 사용할 문자 | `str` | `"-"` |
| `--seed` | 구절 생성에 사용할 시드값 | `int \| None` | `None` |


## 데이터 빌드

`kaikki.org` 한국어 품사별 jsonl 파일과 `ban.json` 차단 규칙을 바탕으로 `words.json`을 생성합니다.  

- **기본 실행**
  ```bash
  uv run python ./scripts/build_words.py
  ```

- **상세 지정 실행**
  ```bash
  uv run python ./scripts/build_words.py \
    --output ./src/ko_phrase/data/words.json \
    --raw-dir ./data/raw \
    --ban-file ./data/ban.json \
    --word-types adv noun adnomial_verb
  ```
  > 옵션 전체 목록은 `uv run python ./scripts/build_words.py --help`을 실행하여 확인할 수 있습니다.


## 참고

이 프로젝트는 [JuAn-Kang / korean-random-words](https://github.com/JuAn-Kang/korean-random-words)에서 아이디어를 얻어 제작되었습니다.


## 라이선스

- **코드**: [LICENSE](./LICENSE)
- **단어 데이터**: [data/raw/LICENSE.md](./data/raw/LICENSE.md)
