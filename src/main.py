import json
import os
import shutil
import sys
import time
from typing import Any

from animation import (
    BOLD,
    CYAN,
    RED,
    RESET,
    arrive_at_42,
    b1f_door_unlock,
    b1f_keypad_wrong,
    boss_clear_mail,
    boss_comm,
    brute_force_attack,
    card_scan,
    clear_window,
    data_transfer_loading,
    erase_logs,
    escape_sequence,
    face_scan_error,
    full_sgoinfre,
    head_for_42,
    hide_cursor,
    home_ambush,
    login_success,
    mail_from_boss,
    mission_complete,
    password_wrong,
    reply_mail,
    server_warning,
    show_cursor,
    window_alarm,
)
from input_control import (
    flush_stdin,
    is_skipping_to_choice,
    realtime_input_mode,
    reset_fast_forward,
    reset_skip_mode,
    wait_with_skip,
)

FILE_NAME = "../scenario/scenario.json"
SCENARIO_FILE = os.path.join(os.path.dirname(__file__), FILE_NAME)

START_MONTH = 12
START_DAY = 23
START_HOUR = 23
START_MINUTE = 59
START_TIME_MINUTES = START_HOUR * 60 + START_MINUTE

# 12/23 23:59 から 103分後 = 12/24 01:42（これを超えたら強制BAD END）
DEADLINE_MINUTES = 103
TIMEOUT_START_NODE = "time_over_alarm"
DEADLINE_EXEMPT_BRANCHES = {
    "escape_sequence",
    "die_at_home",
    "break_window",
    "brute_force_attack",
    "escape_without_erasing",
    "full_sgoinfre",
    "time_over_alarm",
}

TEXT_SPEED = 0.045
COMMA_WAIT = 0.18
SENTENCE_WAIT = 0.4
STORY_WAIT_AFTER = 1.0

ANIMATION_WAIT_BEFORE = 1.0
ANIMATION_WAIT_AFTER = 1.2

NO_PAUSE_NEXT = ("。", "！", "？", "」", "』", "）", "】", "\n")

ANIMATION = {
    "mail_from_boss": mail_from_boss,
    "reply_mail": reply_mail,
    "home_ambush": home_ambush,
    "head_for_42": head_for_42,
    "arrive_at_42": arrive_at_42,
    "window_alarm": window_alarm,
    "card_scan": card_scan,
    "face_scan_error": face_scan_error,
    "b1f_keypad_wrong": b1f_keypad_wrong,
    "b1f_door_unlock": b1f_door_unlock,
    "boss_comm": boss_comm,
    "server_warning": server_warning,
    "password_wrong": password_wrong,
    "brute_force_attack": brute_force_attack,
    "login_success": login_success,
    "data_transfer_loading": data_transfer_loading,
    "full_sgoinfre": full_sgoinfre,
    "erase_logs": erase_logs,
    "escape_sequence": escape_sequence,
    "boss_clear_mail": boss_clear_mail,
    "mission_complete": mission_complete,
}


def load_scenario(path: str) -> Any:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError as e:
        print(f"{FILE_NAME}の読み込みに失敗しました:", e)
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"{FILE_NAME}の読み込みに失敗しました:", e)
        sys.exit(1)


def apply_effect(state: dict[str, int], effect: Any) -> None:
    if not isinstance(effect, dict):
        return
    for key, value in effect.items():
        if isinstance(value, int) and not isinstance(value, bool):
            state[key] = state.get(key, 0) + value


def format_time(elapsed_minutes: int) -> str:
    total_minutes = START_TIME_MINUTES + elapsed_minutes
    day_offset = total_minutes // (24 * 60)
    minutes_in_day = total_minutes % (24 * 60)
    day = START_DAY + day_offset
    hours = minutes_in_day // 60
    minutes = minutes_in_day % 60
    return f"{START_MONTH:02d}/{day:02d} {hours:02d}:{minutes:02d}"


def draw_clock(state: dict[str, int], is_time_over: bool = False) -> None:
    elapsed = state.get("time", 0)
    clock_text = f"[ {format_time(elapsed)} ]"
    width = shutil.get_terminal_size((80, 24)).columns
    col = max(1, width - len(clock_text) - 1)
    color = RED if is_time_over else CYAN
    sys.stdout.write(f"\0337\033[1;{col}H{color}{BOLD}{clock_text}{RESET}\0338")
    sys.stdout.flush()


def print_story(text: str, speed: float = TEXT_SPEED) -> None:
    hide_cursor()
    try:
        if is_skipping_to_choice():
            sys.stdout.write(text + "\n\n")
            sys.stdout.flush()
            return

        for i, ch in enumerate(text):
            if is_skipping_to_choice():
                sys.stdout.write(text[i:] + "\n\n")
                sys.stdout.flush()
                return

            sys.stdout.write(ch)
            sys.stdout.flush()
            prev_ch = text[i - 1] if i > 0 else ""
            next_ch = text[i + 1] if i + 1 < len(text) else ""
            if ch == "\n":
                wait_with_skip(SENTENCE_WAIT)
            elif (
                ch in ("。", "！", "？")
                or (ch in ("」", "』") and prev_ch in ("。", "！", "？"))
            ) and next_ch not in NO_PAUSE_NEXT:
                wait_with_skip(SENTENCE_WAIT)
            elif ch == "、":
                wait_with_skip(COMMA_WAIT)
            else:
                wait_with_skip(speed)
        print("\n")
    finally:
        show_cursor()


def build_story_text(node: Any, visited: set[str]) -> str:
    text = node.get("text", "")
    hints = node.get("hints")
    if not hints:
        return text

    lines = [text]
    found_count = 0
    for hint in hints:
        if hint.get("requires") in visited:
            lines.append(hint.get("text", ""))
            found_count += 1

    if found_count == len(hints):
        if node.get("complete_text"):
            lines.append(node["complete_text"])
    else:
        if node.get("missing_text"):
            lines.append(node["missing_text"])
    return "\n".join(lines)


def play_node(
    node: Any,
    state: dict[str, int],
    visited: set[str],
    is_time_over: bool = False,
) -> Any:
    if node.get("clear_before"):
        clear_window()
        print()
    node_type = node.get("type")
    draw_clock(state, is_time_over=is_time_over)

    if node_type == "story":
        with realtime_input_mode():
            text = build_story_text(node, visited)
            speed = node.get("speed", TEXT_SPEED)
            wait_after = node.get("wait", STORY_WAIT_AFTER)
            print_story(text, speed=speed)
            wait_with_skip(wait_after)
            reset_fast_forward()
            apply_effect(state, node.get("effect"))
        return node.get("next")

    elif node_type == "choice":
        choices = node.get("choices", [])
        track_visited = node.get("show_visited", False)
        with realtime_input_mode():
            for i, choice in enumerate(choices, 1):
                label = choice["label"]
                if track_visited and choice.get("next") in visited:
                    label = f"{label} (調査済み)"
                print(f"{i}. {label}")
                time.sleep(0.12)
        reset_skip_mode()

        has_error = False
        while True:
            try:
                raw_input = input("> ").strip()
                if raw_input == "":
                    sys.stdout.write("\033[A\r\033[K")
                    sys.stdout.flush()
                    continue
                if raw_input.lower() in ("q", "quit", "exit"):
                    print("終了します。")
                    sys.exit(0)
                idx = int(raw_input) - 1
                if idx < 0:
                    raise IndexError
                choice = node["choices"][idx]
                break
            except (ValueError, IndexError):
                if not has_error:
                    print("\033[A\r\033[K番号を選んでください(終了: q)")
                    has_error = True
                else:
                    print("\033[A\r\033[K\033[A\r\033[K番号を選んでください(終了: q)")
                continue
        apply_effect(state, node.get("effect"))
        apply_effect(state, choice.get("effect"))
        clear_window()
        print()
        return choice.get("next")

    elif node_type == "animation":
        with realtime_input_mode():
            func = node.get("name")
            wait_before = node.get("wait_before", ANIMATION_WAIT_BEFORE)
            wait_after = node.get("wait_after", ANIMATION_WAIT_AFTER)
            wait_with_skip(wait_before)
            print()
            ANIMATION[func]()
            print()
            wait_with_skip(wait_after)
            reset_fast_forward()
            apply_effect(state, node.get("effect"))
        return node.get("next")

    else:
        print(f"ノードタイプ'{node_type}'が見つかりません。{FILE_NAME}を確認してください。")
        sys.exit(1)


def start_scenario(scenario_json: Any) -> None:
    current_node_id = scenario_json.get("start")
    nodes = scenario_json.get("nodes", {})
    state = {"time": 0}
    visited: set[str] = set()
    is_finished = False
    is_deadline_active = True
    is_time_over = False

    clear_window()
    print()

    while not is_finished:
        current_node = nodes.get(current_node_id)
        if current_node is None:
            print(f"ノード'{current_node_id}'が見つかりません。{FILE_NAME}を確認してください。")
            sys.exit(1)

        if current_node_id in DEADLINE_EXEMPT_BRANCHES:
            is_deadline_active = False

        next_node_id = play_node(
            current_node,
            state,
            visited=visited,
            is_time_over=is_time_over,
        )
        visited.add(current_node_id)

        if next_node_id in DEADLINE_EXEMPT_BRANCHES:
            is_deadline_active = False

        if (
            is_deadline_active
            and next_node_id is not None
            and state.get("time", 0) > DEADLINE_MINUTES
        ):
            is_deadline_active = False
            is_time_over = True
            reset_skip_mode()
            next_node_id = TIMEOUT_START_NODE

        current_node_id = next_node_id
        if current_node_id is None:
            is_finished = True


def main() -> None:
    try:
        scenario_json = load_scenario(SCENARIO_FILE)
        start_scenario(scenario_json)
    except KeyboardInterrupt:
        show_cursor()
        print("\n終了します。")
        sys.exit(0)


if __name__ == "__main__":
    main()
    print("このゲームはフィクションです。実際の42とは、違う描写が含まれます。")
