import random

from ko_phrase import ko_phrase, ko_phrases


def gen_nickname(existing_nicknames: set[str], seed: int | None = None) -> str:
    seed_rng: random.Random = random.Random(seed)
    max_attmpts: int = 1000

    for _ in range(max_attmpts):
        new_nickname: str = ko_phrase(separator=" ", mod_count=1, seed=seed_rng.randrange(2**63))
        if new_nickname not in existing_nicknames:
            return new_nickname
    
    raise RuntimeError(f"Failed to generate unique nickname in {max_attmpts} attempts.")


def gen_codename(prefix: str = "테스트", seed: int | None = None) -> str:
    slug: str = ko_phrase(
        has_adv=False,
        mod_count=1,
        hex_len=8,
        separator="-",
        seed=seed,
    )
    return f"{prefix}-{slug}"


def gen_temp_filename(ext: str, seed: int | None = None) -> str:
    stem: str = ko_phrase(
        has_adv=False,
        mod_count=2,
        hex_len=8,
        separator="-",
        seed=seed,
    )
    return f"{stem}.{ext}"


def main() -> None:
    print("===== 닉네임 생성 =====")
    existing_nicknames: set[str] = set(ko_phrases(count=1000, mod_count=1, separator=" ", seed=20070101))
    for i in range(1, 5):
        new_nickname: str = gen_nickname(existing_nicknames, seed=20050918)
        existing_nicknames.add(new_nickname)
        print(f"{i}: {new_nickname}")
    print()

    print("===== 임시 코드명 생성 =====")
    for i in range(1, 5):
        print(f"{i}: {gen_codename(prefix="테스트", seed=i)}")
    print()
    
    print("===== 임시 파일명 생성 =====")
    for i in range(1, 5):
        print(f"{i}: {gen_temp_filename(ext="tmp", seed=i)}")


if __name__ == "__main__":
    main()
