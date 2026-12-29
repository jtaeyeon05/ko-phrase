import json
import random
from collections.abc import Collection, Iterator
from functools import lru_cache
from importlib.resources import files
from typing import Literal


__all__: list[str] = ["ModKind", "ko_phrase", "ko_phrases"]


ModKind = Literal["adj", "verb"]


@lru_cache(maxsize=1)
def _load_words() -> dict:
    """words.json 로드"""
    words_raw: str = files("ko_phrase").joinpath("data", "words.json").read_text(encoding="utf-8")
    return json.loads(words_raw)


def _collect_pool(
    words: dict,
    *kinds: str,
) -> list[str]:
    """words에서 종류에 맞는 단어 리스트 추출"""
    pool: list[str] = []
    for kind in kinds:
        pool.extend(words.get(kind, []))
    if not pool:
        raise ValueError(f"pool is empty for kinds: {kinds}")
    return pool


def _pick(rng: random.Random, pool: list[str]) -> str:
    """리스트 랜덤 아이템 안전하게 선택"""
    if not pool:
        raise ValueError("Cannot choose randomly because the list is empty.")
    return rng.choice(pool)


def ko_phrase(
    words: dict | None = None,
    *,
    has_adv: bool = True,
    mod_count: int = 2,
    mod_kinds: Collection[ModKind] = ("adj", "verb"),
    hex_len: int = 0,
    separator: str = "-",
    seed: int | None = None,
) -> str:
    """한국어 랜덤 구절 생성"""
    
    if mod_count < 0:
        raise ValueError("mod_count must be greater than or equal to 0.")
    if hex_len < 0:
        raise ValueError("hex_len must be greater than or equal to 0.")
    if mod_count > 0 and not mod_kinds:
        raise ValueError("len(mod_kinds) must be greater than 0.")

    words = _load_words() if words is None else words
    rng: random.Random = random.Random(seed)
    phrase: list[str] = []

    if has_adv:
        phrase.append(_pick(rng, _collect_pool(words, "adv")))
    
    if mod_count > 0:
        if mod_count > 1:
            conjunctive_mod_pool: list[str] = _collect_pool(words, *(f"conjunctive_{kind}" for kind in mod_kinds))
            for _ in range(mod_count - 1):
                phrase.append(_pick(rng, conjunctive_mod_pool))
        
        adnomial_mod_pool: list[str] = _collect_pool(words, *(f"adnomial_{kind}" for kind in mod_kinds))
        phrase.append(_pick(rng, adnomial_mod_pool))

    phrase.append(_pick(rng, _collect_pool(words, "noun")))

    if hex_len > 0:
        hex_: str = rng.randbytes((hex_len + 1) // 2).hex()[:hex_len]
        phrase.append(hex_)
    
    return " ".join(phrase).replace(" ", separator)


def ko_phrases(
    count: int,
    words: dict | None = None,
    *,
    has_adv: bool = True,
    mod_count: int = 2,
    mod_kinds: Collection[ModKind] = ("adj", "verb"),
    hex_len: int = 0,
    separator: str = "-",
    seed: int | None = None,
) -> Iterator[str]:
    """한국어 랜덤 구절 이터레이터 생성"""
    
    if count < 0:
        raise ValueError("count must be greater than or equal to 0.")
    
    seed_rng: random.Random = random.Random(seed)

    for _ in range(count):
        item_seed: int | None = seed_rng.randrange(2 ** 63) if seed is not None else None
        yield ko_phrase(
            words=words,
            has_adv=has_adv,
            mod_count=mod_count,
            mod_kinds=mod_kinds,
            hex_len=hex_len,
            separator=separator,
            seed=item_seed,
        )
