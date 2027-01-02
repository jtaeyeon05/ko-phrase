from ko_phrase import ko_phrase, ko_phrases


def main() -> None:
    print(f"===== 기본 구절 생성 =====")
    print(ko_phrase())
    print()

    print("=== 옵션 지정 구절 생성 ===")
    print(f"부사 제외: {ko_phrase(has_adv=False, seed=0)}")
    print(f"명사만 생성: {ko_phrase(has_adv=False, mod_count=0, seed=1)}")
    print(f"수식어 1개: {ko_phrase(mod_count=1, seed=2)}")
    print(f"수식어 4개: {ko_phrase(mod_count=4, seed=3)}")
    print(f"형용사 수식어: {ko_phrase(mod_kinds=("adj",), seed=4)}")
    print(f"띄어쓰기 구분 문자: {ko_phrase(separator=" ", seed=5)}")
    print(f"8자리 16진수 난수 구분자: {ko_phrase(hex_len=8, seed=6)}")
    print()

    print("===== 여러 구절 생성 =====")
    for i, phrase in enumerate(ko_phrases(4, seed=2005), start=1):
        print(f"{i}: {phrase}")
    print()

    print("===== 시드 고정 구절 생성 =====")
    seed = 918
    first: str = ko_phrase(seed=seed)
    second: str = ko_phrase(seed=seed)
    print(f"seed: {seed}")
    print(f"first: {first}")
    print(f"second: {second}")


if __name__ == "__main__":
    main()
