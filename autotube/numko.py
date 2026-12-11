"""자막용 숫자 표기(1년 전, 4.8%)를 TTS가 읽을 한글 소리로 바꿉니다.
자막은 원문 그대로 두고, 음성 합성 직전에만 speakable()을 씁니다."""
import re

DIG = "영일이삼사오육칠팔구"
NATIVE = {1: "한", 2: "두", 3: "세", 4: "네", 5: "다섯", 6: "여섯", 7: "일곱", 8: "여덟", 9: "아홉"}
TENS = {1: "열", 2: "스물", 3: "서른", 4: "마흔", 5: "쉰", 6: "예순", 7: "일흔", 8: "여든", 9: "아흔"}
# 고유어(한 개, 열 시)로 읽는 단위
NATIVE_UNITS = ["시간", "시", "개월", "개", "명", "살", "마리", "가지", "번째", "번", "권", "잔", "곳", "군데", "달", "켤레", "대", "장"]
EN = {"0": "제로", "1": "원", "2": "투", "3": "쓰리", "4": "포", "5": "파이브", "6": "식스", "7": "세븐", "8": "에잇", "9": "나인"}


def sino(n: int) -> str:
    """한자어 읽기: 2025 → 이천이십오, 0 → 영."""
    if n == 0:
        return "영"
    out = []
    for big, name in ((10 ** 12, "조"), (10 ** 8, "억"), (10 ** 4, "만")):
        if n >= big:
            q, n = divmod(n, big)
            out.append(("" if (q == 1 and name == "만") else _under_10000(q)) + name)
    if n:
        out.append(_under_10000(n))
    return " ".join(out)


def _under_10000(n: int) -> str:
    s = ""
    for val, name in ((1000, "천"), (100, "백"), (10, "십")):
        q, n = divmod(n, val)
        if q:
            s += ("" if q == 1 else DIG[q]) + name
    if n:
        s += DIG[n]
    return s


def native(n: int, ordinal=False) -> str:
    """고유어 읽기(1~99): 3 → 세, 20 → 스무, 첫(번째)."""
    if ordinal and n == 1:
        return "첫"
    if not 0 < n < 100:
        return sino(n)
    t, o = divmod(n, 10)
    if o == 0:
        return "스무" if t == 2 else TENS[t]
    return (TENS[t] if t else "") + NATIVE[o]


def _decimal(s: str) -> str:
    a, _, b = s.partition(".")
    out = sino(int(a))
    if b:
        out += " 점 " + " ".join(DIG[int(c)] for c in b)
    return out


# 자막엔 영문 그대로, 음성은 한글 발음
WORDS = {"NJZ": "엔제이지", "tvN": "티비엔", "TVN": "티비엔", "AI": "에이아이", "KBS": "케이비에스", "MBC": "엠비씨", "SBS": "에스비에스",
         "JTBC": "제이티비씨", "OTT": "오티티", "CEO": "씨이오", "SNS": "에스엔에스", "MZ": "엠지", "PD": "피디",
         "GPT": "지피티", "UC": "유씨", "mL": "밀리리터", "TWh": "테라와트시", "Wh": "와트시"}


def speakable(text: str) -> str:
    t = text
    for en, ko in WORDS.items():
        t = re.sub(rf"(?<![A-Za-z]){en}(?![A-Za-z])", ko, t)
    t = re.sub(r"(\d),(\d{3})", r"\1\2", t)  # 1,163 → 1163
    t = re.sub(r"(\d),(\d{3})", r"\1\2", t)
    # 1만 → 만 (일만이라고 읽지 않음)
    t = re.sub(r"(?<![\d.])1\s*(?=만)", "", t)
    # 시즌2 / 시즌 2 → 시즌 투
    t = re.sub(r"시즌\s*(\d)(?!\d)", lambda m: "시즌 " + EN[m.group(1)], t)
    # 시그널2 처럼 이름 뒤에 붙은 한 자리 숫자 → 투
    t = re.sub(r"(?<=[가-힣A-Za-z])(\d)(?![\d가-힣.%])", lambda m: " " + EN[m.group(1)], t)
    # 퍼센트·배·점
    t = re.sub(r"(\d+(?:\.\d+)?)\s*%", lambda m: _decimal(m.group(1)) + " 퍼센트", t)
    t = re.sub(r"(\d+\.\d+)", lambda m: _decimal(m.group(1)), t)
    # 월: 6월 → 유월, 10월 → 시월
    t = re.sub(r"(\d+)\s*월", lambda m: {6: "유", 10: "시"}.get(int(m.group(1)), sino(int(m.group(1)))) + "월", t)
    # 고유어 단위 (분·초는 한자어)
    units = "|".join(NATIVE_UNITS)
    def _nat(m):
        n, unit = int(m.group(1)), m.group(2)
        if unit == "시" and n > 24:
            return sino(n) + " " + unit
        if unit == "대" and n >= 10:  # 20대(나이) 는 이십 대
            return sino(n) + " " + unit
        return native(n, ordinal=unit == "번째") + " " + unit
    t = re.sub(rf"(\d+)\s*({units})(?![가-힣]*즌)", _nat, t)
    # 나머지는 한자어 (년·일·회·분·원·주년 등)
    t = re.sub(r"(\d+)\s*(?=[가-힣])", lambda m: sino(int(m.group(1))) + " ", t)
    t = re.sub(r"\d+", lambda m: sino(int(m.group(0))), t)
    return re.sub(r"\s{2,}", " ", t).strip()


if __name__ == "__main__":
    for s in ["지난 12월 7일 밤 10시, 새 드라마가 시작됐어요.", "1년 전 은퇴", "첫 방송 시청률은 4.8%.",
              "이천사 년", "2004년, 영화로 데뷔", "2025년 12월 5일", "8부작", "20주년", "30년 전 일", "21년 만의 은퇴",
              "3개", "1번째", "2번", "20대", "1,163회", "시즌 2", "시그널2", "6월 10월", "3시 30분", "10년 가까이"]:
        print(s, "→", speakable(s))
