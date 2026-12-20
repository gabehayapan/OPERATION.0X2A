import os
import random
import sys
import unicodedata

from input_control import is_skipping_to_choice, wait_with_skip

# ==========================================
# COLORS & STYLES
# ==========================================

RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
GRAY = "\033[90m"
BOLD = "\033[1m"
RESET = "\033[0m"


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def clear_window() -> None:
    """ターミナルの表示をクリアする"""
    os.system("cls" if os.name == "nt" else "clear")


def hide_cursor() -> None:
    sys.stdout.write("\033[?25l")
    sys.stdout.flush()


def show_cursor() -> None:
    sys.stdout.write("\033[?25h")
    sys.stdout.flush()


def type_text(text: str, delay: float = 0.05, color: str = "", end: str = "\n") -> None:
    """1文字ずつ順番に表示する"""
    if color:
        sys.stdout.write(color)
    for i, ch in enumerate(text):
        if is_skipping_to_choice():
            sys.stdout.write(text[i:])
            sys.stdout.flush()
            break
        sys.stdout.write(ch)
        sys.stdout.flush()
        wait_with_skip(delay)
    if color:
        sys.stdout.write(RESET)
    sys.stdout.write(end)
    sys.stdout.flush()


def play_frames(frames: list[list[str]], delay: float = 0.2) -> None:
    """複数行のフレームを同じ位置で切り替えて表示する"""
    if not frames:
        return
    height = len(frames[0])
    hide_cursor()
    try:
        for i, frame in enumerate(frames):
            if i > 0:
                sys.stdout.write(f"\033[{height}A")
            if is_skipping_to_choice():
                for line in frames[-1]:
                    sys.stdout.write(f"\r\033[K{line}\n")
                sys.stdout.flush()
                break
            for line in frame:
                sys.stdout.write(f"\r\033[K{line}\n")
            sys.stdout.flush()
            wait_with_skip(delay)
    finally:
        show_cursor()


def _display_width(text: str) -> int:
    width = 0
    for ch in text:
        if unicodedata.east_asian_width(ch) in ("F", "W"):
            width += 2
        else:
            width += 1
    return width


def _pad(text: str, width: int) -> str:
    return text + " " * max(0, width - _display_width(text))


def _build_phone_frame(lines: list[str], total_rows: int = 6) -> list[str]:
    inner = 32
    padded = lines + [""] * (total_rows - len(lines))
    body = [f"  | {_pad(row, inner)} |" for row in padded[:total_rows]]
    return [
        "  .----------------------------------.",
        "  |            [ ====== ]            |",
        "  |----------------------------------|",
        *body,
        "  |----------------------------------|",
        "  |               (  )               |",
        "  '----------------------------------'",
    ]


def show_phone(header: str, message_lines: list[str]) -> None:
    """スマホを表示し、メッセージを順番に表示する"""
    frames = [_build_phone_frame([])]
    current = [header, ""]
    frames.append(_build_phone_frame(current.copy()))
    for line in message_lines:
        current.append(line)
        frames.append(_build_phone_frame(current.copy()))
    play_frames(frames, delay=0.65)


def flash_alarm(message: str, times: int = 5, delay: float = 0.22) -> None:
    """赤く点滅するアラームを表示する"""
    inner = max(30, len(message) + 6)
    border = "+" + "-" * inner + "+"
    text_line = "|" + message.center(inner) + "|"
    empty_line = "|" + " " * inner + "|"

    on_frame = [
        f"  {RED}{BOLD}{border}{RESET}",
        f"  {RED}{BOLD}{empty_line}{RESET}",
        f"  {RED}{BOLD}{text_line}{RESET}",
        f"  {RED}{BOLD}{empty_line}{RESET}",
        f"  {RED}{BOLD}{border}{RESET}",
    ]
    off_frame = [
        f"  {GRAY}{border}{RESET}",
        f"  {GRAY}{empty_line}{RESET}",
        f"  {GRAY}{empty_line}{RESET}",
        f"  {GRAY}{empty_line}{RESET}",
        f"  {GRAY}{border}{RESET}",
    ]

    frames: list[list[str]] = []
    for _ in range(times):
        frames.append(on_frame)
        frames.append(off_frame)
    frames.append(on_frame)
    play_frames(frames, delay=delay)


# ==========================================
# ANIMATIONS
# ==========================================

def mail_from_boss() -> None:
    show_phone(
        "From: BOSS",
        [
            "おい、お前に42への侵入を頼む。",
            "我々DEEP THOUGHTの命運が",
            "かかってる。心して挑め。",
        ],
    )


def reply_mail() -> None:
    show_phone(
        "To: BOSS",
        [
            "BOSS、了解です！",
        ],
    )


def home_ambush() -> None:
    hide_cursor()
    try:
        sys.stdout.write(f"  {RED}{BOLD}――ッ！！{RESET}\n")
        sys.stdout.flush()
        wait_with_skip(0.25)
        clear_window()
        wait_with_skip(1.6)
    finally:
        show_cursor()


def head_for_42() -> None:
    sky_top = "      .___.               |  |           ._____.            |  |    "
    sky_mid = "  .___|:::|___.       .___|__|___.       |:::::|        .___|__|___."
    road_bg = "====    ====    ====    ====    ====    ====    ====    ====    "
    width = 44

    frames: list[list[str]] = []
    for step in range(24):
        s_offset = step % len(sky_top)
        s1 = (sky_top * 2)[s_offset : s_offset + width]
        s2 = (sky_mid * 2)[s_offset : s_offset + width]

        r_offset = (step * 3) % len(road_bg)
        road = (road_bg * 2)[r_offset : r_offset + (width - 14)]

        frames.append([
            f"  {GRAY}{s1}{RESET}",
            f"  {GRAY}{s2}{RESET}",
            f"  {GRAY}{'_' * width}{RESET}",
            "       ,_o",
            "     .-/c-/,  ",
            f"    (_)'==(_) {road}",
        ])
    play_frames(frames, delay=0.08)


def arrive_at_42() -> None:
    building = [
        f"                            {GRAY}._________________.{RESET}",
        f"                            {GRAY}|{RESET}     {CYAN}{BOLD}[ 4 2 ]{RESET}     {GRAY}|{RESET}",
        f"                            {GRAY}|  :::  :::  :::  |{RESET}",
        f"                            {GRAY}|  :::  ___  :::  |{RESET}",
        f"  {GRAY}__________________________|______|   |______|____{RESET}",
    ]

    frames: list[list[str]] = []
    positions = [0, 3, 6, 8, 10, 11, 12, 12, 12, 12]
    for x in positions:
        pad = " " * x
        frames.append([
            *building,
            f"  {pad}   ,_o",
            f"  {pad} .-/c-/,  ",
            f"  {pad}(_)'==(_)",
        ])

    parked_pad = " " * 12
    frames.append([
        *building,
        f"  {parked_pad}            o",
        f"  {parked_pad} .-,_      /|\\",
        f"  {parked_pad}(_)'==(_)  / \\",
    ])
    play_frames(frames, delay=0.09)


def window_alarm() -> None:
    flash_alarm("!! SECURITY ALARM !!")


def card_scan() -> None:
    frames = [
        ["  [ CARD READER ] Scanning.  "],
        ["  [ CARD READER ] Scanning.. "],
        ["  [ CARD READER ] Scanning..."],
        [f"  {GREEN}{BOLD}[ CARD READER ] ACCESS GRANTED{RESET}"],
    ]
    play_frames(frames, delay=0.3)


def face_scan_error() -> None:
    frames = [
        [
            "  .--------------.",
            "  | [===]  SCAN  |",
            "  |   ( o  o )   |",
            "  |      ..      |",
            "  '--------------'",
        ],
        [
            "  .--------------.",
            f"  {CYAN}|--------------|{RESET}",
            "  |   ( o  o )   |",
            "  |      ..      |",
            "  '--------------'",
        ],
        [
            "  .--------------.",
            "  | [===]  SCAN  |",
            f"  {CYAN}|--------------|{RESET}",
            "  |      ..      |",
            "  '--------------'",
        ],
        [
            "  .--------------.",
            "  | [===]  SCAN  |",
            "  |   ( o  o )   |",
            f"  {CYAN}|--------------|{RESET}",
            "  '--------------'",
        ],
        [
            f"  {RED}{BOLD}.--------------.{RESET}",
            f"  {RED}{BOLD}|    ERROR!    |{RESET}",
            f"  {RED}{BOLD}| UNKNOWN FACE |{RESET}",
            f"  {RED}{BOLD}|              |{RESET}",
            f"  {RED}{BOLD}'--------------'{RESET}",
        ],
    ]
    play_frames(frames, delay=0.25)


def b1f_keypad_wrong() -> None:
    frames = [
        ["  KEYPAD: [ * _ _ _ ]"],
        ["  KEYPAD: [ * * _ _ ]"],
        ["  KEYPAD: [ * * * _ ]"],
        ["  KEYPAD: [ * * * * ]"],
        [f"  {RED}{BOLD}KEYPAD: [ INVALID PASSCODE ]{RESET}"],
    ]
    play_frames(frames, delay=0.22)


def b1f_door_unlock() -> None:
    frames = [
        [
            "  KEYPAD: [ * * * * ]",
            "  +--------+--------+",
            "  |        |        |",
            "  |     [LOCKED]    |",
            "  |        |        |",
            "  +--------+--------+",
        ],
        [
            f"  {GREEN}KEYPAD: [ UNLOCKED ]{RESET}",
            "  +--------+--------+",
            "  |      |   |      |",
            "  |      |   |      |",
            "  |      |   |      |",
            "  +--------+--------+",
        ],
        [
            f"  {GREEN}{BOLD}KEYPAD: [ LOCK RELEASED ]{RESET}",
            "  +--------+--------+",
            "  |   |         |   |",
            "  |   |         |   |",
            "  |   |         |   |",
            "  +--------+--------+",
        ],
    ]
    play_frames(frames, delay=0.35)


def boss_comm() -> None:
    dialogue = [
        (f"{CYAN}{BOLD}[BOSS]{RESET}", "おい、何をしている。もうあまり時間がないぞ。急げ。……いいか、絶対に証拠は残すなよ。"),
        (f"{GREEN}{BOLD}[ 俺 ]{RESET}", "うわっ、いきなり大音量で通信してこないでくださいよボス！心臓止まるかと思った……"),
        (f"{CYAN}{BOLD}[BOSS]{RESET}", "くだらないことを言っている暇があったら進め。以上だ。"),
    ]
    print(f"  {GRAY}--- [ TRANSCEIVER : CONNECTED ] ---{RESET}")
    for speaker, line in dialogue:
        sys.stdout.write(f"  {speaker} ")
        sys.stdout.flush()
        type_text(line, delay=0.045)
        wait_with_skip(0.65)
    print(f"  {GRAY}--- [ TRANSCEIVER : DISCONNECTED ] ---{RESET}")


def server_warning() -> None:
    flash_alarm("!! SERVER WARNING !!")


def password_wrong() -> None:
    frames = [
        ["  > Verifying password.  "],
        ["  > Verifying password.. "],
        ["  > Verifying password..."],
        [f"  {RED}{BOLD}> ACCESS DENIED{RESET}"],
    ]
    play_frames(frames, delay=0.25)


def brute_force_attack() -> None:
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_"
    frames: list[list[str]] = []
    for _ in range(16):
        attempt = "".join(random.choice(chars) for _ in range(9))
        frames.append([f"  > Trying password: {attempt}"])
    frames.append([f"  {RED}{BOLD}> ERROR: BRUTE FORCE DETECTED{RESET}"])
    play_frames(frames, delay=0.06)


def login_success() -> None:
    frames = [
        ["  > Verifying password.  "],
        ["  > Verifying password.. "],
        ["  > Verifying password..."],
        [f"  {GREEN}{BOLD}> ACCESS GRANTED - WELCOME, ROOT{RESET}"],
    ]
    play_frames(frames, delay=0.25)


def data_transfer_loading() -> None:
    bar_width = 20
    hide_cursor()
    try:
        if not is_skipping_to_choice():
            for pct in range(0, 100, 5):
                if is_skipping_to_choice():
                    break
                filled = bar_width * pct // 100
                bar = "#" * filled + "-" * (bar_width - filled)
                sys.stdout.write(f"\r\033[K  Transferring: [{bar}] {pct:3d}%")
                sys.stdout.flush()
                wait_with_skip(0.06)

        if not is_skipping_to_choice():
            bar_99 = "#" * (bar_width - 1) + "-"
            sys.stdout.write(f"\r\033[K  Transferring: [{bar_99}]  99%")
            sys.stdout.flush()
            wait_with_skip(0.8)

        bar_100 = "#" * bar_width
        sys.stdout.write(
            f"\r\033[K  {GREEN}{BOLD}Transferring: [{bar_100}] 100% COMPLETE{RESET}\n"
        )
        sys.stdout.flush()
    finally:
        show_cursor()


def full_sgoinfre() -> None:
    frames = [
        ["  /sgoinfre: [#####---------------]  25%"],
        ["  /sgoinfre: [##########----------]  50%"],
        ["  /sgoinfre: [###############-----]  75%"],
        [f"  {YELLOW}/sgoinfre: [###################-]  95%{RESET}"],
        [f"  {RED}{BOLD}/sgoinfre: [####################] 100% FULL!{RESET}"],
    ]
    play_frames(frames, delay=0.25)


def erase_logs() -> None:
    logs = [
        "/var/log/auth.log",
        "/var/log/syslog",
        "bash_history",
    ]
    for log in logs:
        sys.stdout.write(f"  Removing {log} ... ")
        sys.stdout.flush()
        wait_with_skip(0.25)
        print(f"{GREEN}OK{RESET}")
    print(f"  {GREEN}{BOLD}[ ALL LOGS ERASED ]{RESET}")


def escape_sequence() -> None:
    total = 20
    frames: list[list[str]] = []
    for pos in range(total):
        runner = "o/" if pos % 2 == 0 else "/o"
        left = " " * pos
        right = " " * (total - 1 - pos)
        frames.append([
            f"  {RED}[ROBOT] >>{RESET} {left}{runner}{right} {GREEN}[EXIT]{RESET}"
        ])
    frames.append([f"  {GREEN}{BOLD}[ ESCAPED ]{RESET}"])
    play_frames(frames, delay=0.08)


def boss_clear_mail() -> None:
    show_phone(
        "From: BOSS",
        [
            "データ受領、AIの置換も確認した。",
            "証拠も残っていない。よくやった。",
            "次回も任せたぞ。",
        ],
    )


def mission_complete() -> None:
    print(f"  {GREEN}{BOLD}+------------------------------------+{RESET}")
    sys.stdout.write(f"  {GREEN}{BOLD}|{RESET}          ")
    sys.stdout.flush()
    type_text("MISSION COMPLETE", delay=0.07, color=GREEN + BOLD, end="")
    print(f"          {GREEN}{BOLD}|{RESET}")
    print(f"  {GREEN}{BOLD}+------------------------------------+{RESET}")


if __name__ == "__main__":
    # 単体テスト用: python3 src/animation.py [関数名]
    all_animations = [
        mail_from_boss,
        reply_mail,
        home_ambush,
        head_for_42,
        arrive_at_42,
        window_alarm,
        card_scan,
        face_scan_error,
        b1f_keypad_wrong,
        b1f_door_unlock,
        boss_comm,
        server_warning,
        password_wrong,
        brute_force_attack,
        login_success,
        data_transfer_loading,
        full_sgoinfre,
        erase_logs,
        escape_sequence,
        boss_clear_mail,
        mission_complete,
    ]
    target = sys.argv[1] if len(sys.argv) > 1 else None
    for fn in all_animations:
        if target is None or fn.__name__ == target:
            print(f"\n--- {fn.__name__} ---")
            fn()
