import os, sys, json
from typing import Any

from animation import (
    clear_window,
    mail_from_boss,
    reply_mail,
    head_for_42,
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
    mission_complete
)

FILE_NAME = "../scenario/scenario.json"
SCENARIO_FILE = os.path.join(os.path.dirname(__file__), FILE_NAME)

START_HOUR = 23
START_MINUTE = 59
START_TIME_MINUTES = START_HOUR * 60 + START_MINUTE

ANIMATION = {
    "mail_from_boss": mail_from_boss,
    "reply_mail": reply_mail,
    "head_for_42": head_for_42,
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
    "mission_complete": mission_complete
}

def load_scenario(path: str) -> Any:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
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
    total_minutes = (START_TIME_MINUTES + elapsed_minutes) % (24 * 60)
    hours = total_minutes // 60
    minutes = total_minutes % 60
    return f"{hours:02d}:{minutes:02d}"

def print_time(state: dict[str, int]) -> None:
    elapsed = state.get("time", 0)
    print(f"time: {format_time(elapsed)} (+{elapsed}min)")

def print_current_node(node: Any, state: dict[str, int]) -> Any:
    node_type = node.get("type")
    print_time(state)
    if node_type == "story":
        text = node.get("text", "")
        print("story:")
        print(text)
        apply_effect(state, node.get("effect"))
        return node.get("next")
    elif node_type == "choice":
        choices = node.get("choices", [])
        print("choice:")
        for i, choice in enumerate(choices, 1):
            print(f"{i}. {choice['label']}")
        while True:
            try:
                raw_input = input("> ").strip()
                if raw_input.lower() in ("q", "quit", "exit"):
                    print("終了します。")
                    sys.exit(0)
                idx = int(raw_input) - 1
                if idx < 0:
                    raise IndexError
                choice = node["choices"][idx]
                break
            except (ValueError, IndexError):
                print("番号を選んでください(終了: q)")
                continue
        apply_effect(state, node.get("effect"))
        apply_effect(state, choice.get("effect"))
        clear_window()
        return choice.get("next")
    elif node_type == "animation":
        func = node.get("name")
        print("animation:")
        print(func)
        ANIMATION[func]()
        apply_effect(state, node.get("effect"))
        return node.get("next")
    else:
        print(f"ノードタイプ'{node_type}'が見つかりません。{FILE_NAME}を確認してください。")
        sys.exit(1)

def start_scenario(scenario_json: Any) -> None:
    current_node_id = scenario_json.get("start")
    nodes = scenario_json.get("nodes", {})
    state = {"time": 0}
    is_finished = False

    while not is_finished:
        current_node = nodes.get(current_node_id)
        if current_node is None:
            print(f"ノード'{current_node_id}'が見つかりません。{FILE_NAME}を確認してください。")
            sys.exit(1)
        current_node_id = print_current_node(current_node, state)
        if current_node_id is None:
            is_finished = True

def main():
    scenario_json = load_scenario(SCENARIO_FILE)
    start_scenario(scenario_json)

if __name__ == "__main__":
    main()
    print("このゲームはフィクションです。実際の42とは、違う描写が含まれます。")
