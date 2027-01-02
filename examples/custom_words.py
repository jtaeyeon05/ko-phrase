from collections.abc import Iterator
from pprint import pprint

from ko_phrase import ko_phrases


MY_WORDS: dict = {
    "adv": ["멋지게", "힘차게", "죽을 각오로", "달콤하게", "한 번뿐인 인생이기에", "스리슬쩍", "몰래", "당당하게", "새해를 맞아", "감히", ],
    "conjunctive_verb": ["구글링하고", "밑장을 빼고", "한 잔 하고", "인사가 되고", "춤을 추고", "느린 시간을 살고", "난로에 손을 가까이 하고", "시간 여행을 하고", "몽상하고", "이의를 제기하고", "아닌 것은 아니라고 말하고", "휴대폰을 충전하고", ],
    "adnomial_verb": ["구글링하는", "밑장을 빼는", "한 잔 하는", "인사가 되는", "춤을 추는", "느린 시간을 사는", "난로에 손을 가까이 하는", "시간 여행을 하는", "몽상하는", "이의를 제기하는", "아닌 것은 아니라고 말하는", "휴대폰을 충전하는", ],
    "noun": ["남수마트라뿔개구리", "윌리엄두꺼비머리거북", "대서양처브고등어", "까치기러기", "거제도롱뇽", "망치머리박쥐", "미꾸라지", "티타노사우루스", "한국멧토끼", ],
}


def main() -> None:
    print("===== 커스텀 단어 사전 =====")
    pprint(MY_WORDS, indent=2)
    print()

    print("===== 커스텀 단어 사전 구절 생성 =====")
    phrases: Iterator[str] = ko_phrases(
        count=6, 
        words=MY_WORDS, 
        mod_kinds=("verb",), 
        separator=" ", 
        seed=67
    )
    for i, phrase in enumerate(phrases, start=1):
        print(f"{i}: {phrase}")


if __name__ == "__main__":
    main()
