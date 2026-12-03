import os, sys, json
from typing import Any

FILE_NAME = "../scenario/scenario.json"
SCENARIO_FILE = os.path.join(os.path.dirname(__file__), FILE_NAME)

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

def print_current_node(node: Any) -> str:
    node_type = node.get("type")
    if node_type == "story":
        text = node.get("text", "")
        print("story:")
        print(text)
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
                choice = node["choices"][idx]
                break
            except (ValueError, IndexError):
                print("番号を選んでください(終了: q)")
                continue
        return choice.get("next")
    elif node_type == "animation":
        func = node.get("name")
        print("animation:")
        print(func)
        return node.get("next")
    else:
        print(f"ノードタイプ'{node_type}'が見つかりません。{FILE_NAME}を確認してください。")
        sys.exit(1)

def start_scenario(scenario_json: Any) -> None:
    current_node_id = scenario_json.get("start")
    nodes = scenario_json.get("nodes", {})
    is_finished = False

    while not is_finished:
        current_node = nodes.get(current_node_id)
        if current_node is None:
            print(f"ノード'{current_node_id}'が見つかりません。{FILE_NAME}を確認してください。")
            sys.exit(1)
        current_node_id = print_current_node(current_node)

def main():
    scenario_json = load_scenario(SCENARIO_FILE)
    start_scenario(scenario_json)

if __name__ == "__main__":
    main()
