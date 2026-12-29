"""build_words.py - kaikki.org 한국어 품사별 jsonl 파일과 ban.json 차단 규칙을 바탕으로 words.json을 생성합니다.

사용법:
  uv run python ./scripts/build_words.py
  uv run python ./scripts/build_words.py --word-types noun adv --log-level DEBUG
"""


import json
import logging
import re
from pathlib import Path


HANJA_PATTERN: re.Pattern[str] = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")
PROHIBITED_WORD_PATTERN: re.Pattern[str] = re.compile("[^가-힣ㄱ-ㅎㅏ-ㅣ0-9a-zA-Z ]")


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
_logger: logging.Logger = logging.getLogger(__name__)


def _has_hanja(text: str) -> bool:
    """텍스트 한자 포함 여부 검사"""
    return bool(HANJA_PATTERN.search(text))


def _get_hangeul_word(entry: dict) -> str | None:
    """word 추출 반환, word에 한자가 포함되어 있을 경우 한글 형태를 찾아 반환"""
    word: str | None  = entry.get("word")

    if word and _has_hanja(word):
        words: list[dict] = list(
            filter(
                lambda form: form.get("form") \
                    and not _has_hanja(form.get("form")) \
                        and "hangeul" in form.get("tags", []), 
                entry.get("forms", [])
            )
        )
        word = words[0].get("form") if words else None
    
    return word


def _is_word_banned(
    word: str | None, 
    banned_words: set[str] = set(),
) -> bool:
    """word 자체 차단 여부 확인"""
    return not word \
        or word in banned_words \
            or bool(PROHIBITED_WORD_PATTERN.search(word))


def _dump_json_depth1(data: dict, path: Path) -> None:
    """최상위 키만 줄바꿈하고, 각 값은 한 줄로 저장"""
    path.parent.mkdir(parents=True, exist_ok=True)
    lines: list[str] = [
        f"  {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}"
        for k, v in data.items()
    ]
    content: str = f"{{\n{",\n".join(lines)}\n}}"
    path.write_text(content, encoding="utf-8")


def _is_sense_banned(
    entry: dict, 
    banned_tags: set[str] = set(), 
    banned_categories: set[str] = set(), 
    banned_topics: set[str] = set(),
) -> bool:
    """word 특성 차단 여부 확인"""
    for sense in entry.get("senses", []):
        for tag in sense.get("tags", []):
            if tag and tag in banned_tags:
                return True
        for category in sense.get("categories", []):
            category_name = category.get("name")
            if category_name and category_name in banned_categories:
                return True
        for topic in sense.get("topics", []):
            if topic and topic in banned_topics:
                return True
    return False


def build_adj(
    adj_jsonl_path: Path, 
    banned_tags: set[str] = set(),
    banned_categories: set[str] = set(),
    banned_topics: set[str] = set(),
    banned_words: set[str] = set(),
) -> dict[str, list[str]]:
    """형용사 데이터 빌드"""

    adnomial_adj_set: set[str] = set()
    conjunctive_adj_set: set[str] = set()

    def filter_adnomial(form: dict) -> bool:
        """관형사 필터 함수(폼 존재, -신 제거, 한자 제거, determiner/present 태그 확인)"""
        tags: list[str] = form.get("tags", [])
        return form.get("form") and form.get("form")[-1] != "신" and not _has_hanja(form.get("form")) and "determiner" in tags and "present" in tags

    def filter_conjunctive(form: dict) -> bool:
        """형용사 연결형 필터 함수(폼 존재, -시고 제거, 한자 제거, conjunctive 태그 확인)"""
        tags: list[str] = form.get("tags", [])
        return form.get("form") and form.get("form")[-2:] != "시고" and not _has_hanja(form.get("form")) and "conjunctive" in tags

    with open(adj_jsonl_path, mode="r", encoding="utf-8") as f:
        for line in f:
            if not line.strip(): continue

            adj_dict = json.loads(line)
            adj: str | None = _get_hangeul_word(adj_dict)

            # 변형된 form을 이용하기에 banned_set을 만들지 않음
            if _is_word_banned(adj, banned_words) \
                or _is_sense_banned(
                    entry=adj_dict, 
                    banned_tags=banned_tags,
                    banned_categories=banned_categories,
                    banned_topics=banned_topics,
                ):
                continue

            # 관형사 및 형용사 연결형 필터링
            adnomials: map[str] = map(lambda form: form.get("form"), filter(filter_adnomial, adj_dict.get("forms", [])))
            conjunctives: map[str] = map(lambda form: form.get("form"), filter(filter_conjunctive, adj_dict.get("forms", [])))

            # 리스트 아이템 추가
            adnomial_adj_set.update(adnomials)
            conjunctive_adj_set.update(conjunctives)

    # 리스트 중복 제거
    adnomial_adj_list: list[str] = list(sorted(adnomial_adj_set))
    conjunctive_adj_list: list[str] = list(sorted(conjunctive_adj_set))

    return {
        "adnomial": adnomial_adj_list,
        "conjunctive": conjunctive_adj_list,
    }


def build_adv(
    adv_jsonl_path: Path,
    banned_tags: set[str] = set(),
    banned_categories: set[str] = set(),
    banned_topics: set[str] = set(),
    banned_words: set[str] = set(),
) -> list[str]:
    """부사 데이터 빌드"""
    
    adv_set: set[str] = set()
    banned_adv_set: set[str | None] = set()

    with open(adv_jsonl_path, mode="r", encoding="utf-8") as f:
        for line in f:
            if not line.strip(): continue

            adv_dict = json.loads(line)
            adv: str | None = _get_hangeul_word(adv_dict)

            if _is_word_banned(adv, banned_words) \
                or _is_sense_banned(
                    entry=adv_dict, 
                    banned_tags=banned_tags,
                    banned_categories=banned_categories,
                    banned_topics=banned_topics,
                ):
                banned_adv_set.add(adv)
            else:
                adv_set.add(adv)

    # 리스트 중복 제거
    return list(sorted(adv_set - banned_adv_set))


def build_noun(
    noun_jsonl_path: Path,
    banned_tags: set[str] = set(),
    banned_categories: set[str] = set(),
    banned_topics: set[str] = set(),
    banned_words: set[str] = set(),
) -> list[str]:
    """명사 데이터 빌드"""
    
    noun_set: set[str] = set()
    banned_noun_set: set[str | None] = set()
    
    with open(noun_jsonl_path, mode="r", encoding="utf-8") as f:
        for line in f:
            if not line.strip(): continue

            noun_dict = json.loads(line)
            noun: str | None = _get_hangeul_word(noun_dict)
            
            if _is_word_banned(noun, banned_words) \
                or _is_sense_banned(
                    entry=noun_dict, 
                    banned_tags=banned_tags,
                    banned_categories=banned_categories,
                    banned_topics=banned_topics,
                ):
                banned_noun_set.add(noun)
            else:
                noun_set.add(noun)

    # 리스트 중복 제거
    return list(sorted(noun_set - banned_noun_set))


def build_verb(
    verb_jsonl_path: Path, 
    banned_tags: set[str] = set(),
    banned_categories: set[str] = set(),
    banned_topics: set[str] = set(),
    banned_words: set[str] = set(),
):
    """동사 데이터 빌드"""

    adnomial_verb_set: set[str] = set()
    conjunctive_verb_set: set[str] = set()

    def filter_adnomial(form: dict) -> bool:
        """관형사 필터 함수(폼 존재, -시는 제거, 한자 제거, determiner/present 태그 확인)"""
        tags: list[str] = form.get("tags", [])
        return form.get("form") and form.get("form")[-2:] != "시는" and not _has_hanja(form.get("form")) and "determiner" in tags and "present" in tags

    def filter_conjunctive(form: dict) -> bool:
        """형용사 연결형 필터 함수(폼 존재, -시고 제거, 한자 제거, conjunctive 태그 확인)"""
        tags: list[str] = form.get("tags", [])
        return form.get("form") and form.get("form")[-2:] != "시고" and not _has_hanja(form.get("form")) and "conjunctive" in tags

    with open(verb_jsonl_path, mode="r", encoding="utf-8") as f:
        for line in f:
            if not line.strip(): continue

            verb_dict = json.loads(line)
            verb: str | None = _get_hangeul_word(verb_dict)

            # 변형된 form을 이용하기에 banned_set을 만들지 않음
            if _is_word_banned(verb, banned_words) \
                or _is_sense_banned(
                    entry=verb_dict, 
                    banned_tags=banned_tags,
                    banned_categories=banned_categories,
                    banned_topics=banned_topics,
                ):
                continue

            # 관형사 및 형용사 연결형 필터링
            adnomials: map[str] = map(lambda form: form.get("form"), filter(filter_adnomial, verb_dict.get("forms", [])))
            conjunctives: map[str] = map(lambda form: form.get("form"), filter(filter_conjunctive, verb_dict.get("forms", [])))

            # 리스트 아이템 추가
            adnomial_verb_set.update(adnomials)
            conjunctive_verb_set.update(conjunctives)

    # 리스트 중복 제거
    adnomial_verb_list: list[str] = list(sorted(adnomial_verb_set))
    conjunctive_verb_list: list[str] = list(sorted(conjunctive_verb_set))
    
    return {
        "adnomial": adnomial_verb_list,
        "conjunctive": conjunctive_verb_list,
    }


if __name__ == "__main__":
    import argparse
    from argparse import Namespace

    # 터미널 매개변수 설정
    parser = argparse.ArgumentParser()

    parser.add_argument("-o", "--output", type=Path, default=Path("./src/ko_phrase/data/words.json"), help="words.json 파일 저장 경로")
    parser.add_argument("--raw-dir", type=Path, default=Path("./data/raw"), help="jsonl 형식의 비가공 입력 데이터 폴더 경로")
    parser.add_argument("--ban-file", type=Path, default=Path("./data/ban.json"), help="차단할 단어/태그/카테고리/주제를 담은 ban.json 데이터 파일 경로")
    parser.add_argument("--log", action=argparse.BooleanOptionalAction, default=True, help="로그를 보여줄지 여부")
    parser.add_argument("--log-level", choices=["NOTSET", "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"], default="INFO", help="보여줄 로그 레벨")
    parser.add_argument("--word-types", choices=["adnomial_adj", "conjunctive_adj", "adv", "noun", "adnomial_verb", "conjunctive_verb"], nargs="+", default=["adnomial_adj", "conjunctive_adj", "adv", "noun", "adnomial_verb", "conjunctive_verb"], help="포함할 값들")

    args: Namespace = parser.parse_args()

    # 로거 설정
    if not args.log:
        _logger.setLevel(logging.CRITICAL + 1)
    else:
        _logger.setLevel(args.log_level)
    _logger.debug("로거 설정 완료")
    
    # ban 읽기
    with open(args.ban_file, mode="r", encoding="utf-8") as f:
        ban_data = json.load(f)
    _logger.debug("ban 로드 완료: %s", args.ban_file)

    # words 추출
    _logger.info("words 추출 시작(types: %s)", args.word_types)
    if "adnomial_adj" in args.word_types or "conjunctive_adj" in args.word_types:
        _logger.debug("adj 추출 시작")
        adj_ban_data = ban_data.get("adj", {})
        adj_data: dict[str, list[dict]] = build_adj(
            adj_jsonl_path=args.raw_dir / "kaikki.org-dictionary-Korean-by-pos-adj.jsonl",
            banned_tags=set(adj_ban_data.get("tags", [])),
            banned_categories=set(adj_ban_data.get("categories", [])),
            banned_topics=set(adj_ban_data.get("topics", [])),
            banned_words=set(adj_ban_data.get("words", [])),
        )
        adnomial_adj_list: list[str] = adj_data.get("adnomial", [])
        conjunctive_adj_list: list[str] = adj_data.get("conjunctive", [])
        _logger.info("adj 추출 완료(adnomial: %d개, conjunctive: %d개)", len(adnomial_adj_list), len(conjunctive_adj_list))

    if "adv" in args.word_types:
        _logger.debug("adv 추출 시작")
        adv_ban_data = ban_data.get("adv", {})
        adv_list: list[str] = build_adv(
            adv_jsonl_path=args.raw_dir / "kaikki.org-dictionary-Korean-by-pos-adv.jsonl",
            banned_tags=set(adv_ban_data.get("tags", [])),
            banned_categories=set(adv_ban_data.get("categories", [])),
            banned_topics=set(adv_ban_data.get("topics", [])),
            banned_words=set(adv_ban_data.get("words", [])),
        )
        _logger.info("adv 추출 완료(%d개)", len(adv_list))

    if "noun" in args.word_types:
        _logger.debug("noun 추출 시작")
        noun_ban_data = ban_data.get("noun", {})
        noun_list: list[str] = build_noun(
            noun_jsonl_path=args.raw_dir / "kaikki.org-dictionary-Korean-by-pos-noun.jsonl",
            banned_tags=set(noun_ban_data.get("tags", [])),
            banned_categories=set(noun_ban_data.get("categories", [])),
            banned_topics=set(noun_ban_data.get("topics", [])),
            banned_words=set(noun_ban_data.get("words", [])),
        )
        _logger.info("noun 추출 완료(%d개)", len(noun_list))

    if "adnomial_verb" in args.word_types or "conjunctive_verb" in args.word_types:
        _logger.debug("verb 추출 시작")
        verb_ban_data = ban_data.get("verb", {})
        verb_data = build_verb(
            verb_jsonl_path=args.raw_dir / "kaikki.org-dictionary-Korean-by-pos-verb.jsonl",
            banned_tags=set(verb_ban_data.get("tags", [])),
            banned_categories=set(verb_ban_data.get("categories", [])),
            banned_topics=set(verb_ban_data.get("topics", [])),
            banned_words=set(verb_ban_data.get("words", [])),
        )
        adnomial_verb_list: list[str] = verb_data.get("adnomial", [])
        conjunctive_verb_list: list[str] = verb_data.get("conjunctive", [])
        _logger.info("verb 추출 완료(adnomial: %d개, conjunctive: %d개)", len(adnomial_verb_list), len(conjunctive_verb_list))
    _logger.info("words 추출 완료")

    # words 저장
    words: dict = {"version": 1}
    if "adnomial_adj" in args.word_types:
        words["adnomial_adj"] = adnomial_adj_list
    if "conjunctive_adj" in args.word_types:
        words["conjunctive_adj"] = conjunctive_adj_list
    if "adv" in args.word_types:
        words["adv"] = adv_list
    if "noun" in args.word_types:
        words["noun"] = noun_list
    if "adnomial_verb" in args.word_types:
        words["adnomial_verb"] = adnomial_verb_list
    if "conjunctive_verb" in args.word_types:
        words["conjunctive_verb"] = conjunctive_verb_list
    
    words_save_path: Path = Path(args.output)
    words_save_path.parent.mkdir(parents=True, exist_ok=True)

    _dump_json_depth1(words, words_save_path)
    _logger.info("words 저장 완료(path: %s, keys: %s)", args.output, list(words.keys()))
