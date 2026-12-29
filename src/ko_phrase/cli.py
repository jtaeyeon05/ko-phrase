import argparse
import sys
from collections.abc import Iterator

from . import ko_phrase, ko_phrases


def _optional_int(value: str) -> int | None:
    """parser용 int | None 타입 검사"""

    if value.lower() in {"none", "null"}:
        return None
    try:
        return int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"Expected int or 'none', got: {value!r}") from exc


def _build_parser() -> argparse.ArgumentParser:
    """cli 파라미터 parser 생성"""
    
    parser = argparse.ArgumentParser(
        prog="ko-phrase",
        description="한국어 랜덤 구절 생성",
    )

    parser.add_argument("-n", "--count", type=int, default=1, help="생성할 구절 개수(기본값: 1)")
    parser.add_argument("--has-adv", action=argparse.BooleanOptionalAction, default=True, help="구절에 부사를 포함할 지 결정하는 값(기본값: True)")
    parser.add_argument("--mod-count", type=int, default=2, help="구절에 포함할 관형사 개수(기본값: 2)")
    parser.add_argument("--mod-kinds", choices=["adj", "verb"], nargs="*", default=["adj", "verb"], help="구절에 포함할 관형사 종류(기본값: [\"adj\", \"verb\"])")
    parser.add_argument("--hex-len", type=int, default=0, help="구절에 포함할 16진수 난수 구분자 길이(기본값: 0)")
    parser.add_argument("--separator", type=str, default="-", help="구절 내에서 단어와 단어 사이를 구분할 때 사용할 문자(기본값: \"-\")")
    parser.add_argument("--seed", type=_optional_int, default=None, help="구절 생성에 사용할 시드값(기본값: None(랜덤))")
    
    return parser


def main(argv: list[str] | None = None) -> int:
    """cli 실행 함수"""

    parser: argparse.ArgumentParser = _build_parser()
    args = parser.parse_args(argv)
    
    if args.count < 1:
        parser.error("--count must be greater than or equal to 1.")

    try:
        if args.count == 1:
            phrase: str = ko_phrase(
                has_adv=args.has_adv,
                mod_count=args.mod_count,
                mod_kinds=args.mod_kinds,
                hex_len=args.hex_len,
                separator=args.separator,
                seed=args.seed,
            )
            print(phrase)
        elif args.count > 1:
            phrases: Iterator[str] = ko_phrases(
                count=args.count,
                has_adv=args.has_adv,
                mod_count=args.mod_count,
                mod_kinds=args.mod_kinds,
                hex_len=args.hex_len,
                separator=args.separator,
                seed=args.seed,
            )
            for phrase in phrases:
                print(phrase)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
