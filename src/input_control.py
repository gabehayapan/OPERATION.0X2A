import os
import select
import sys
import termios
import time
from contextlib import contextmanager

FAST_FORWARD_SCALE = 0.08
FAST_FORWARD_MAX_STEP = 0.02

_fast_forward = False
_skip_to_choice = False


@contextmanager
def realtime_input_mode():
    """
    演出中用の入力モード:
    - ECHOを無効化（押したキーを画面に表示しない）
    - ICANONを無効化（EnterやTabを1キー押した瞬間に検知する）
    """
    if not sys.stdin.isatty():
        yield
        return

    fd = sys.stdin.fileno()
    old_attrs = termios.tcgetattr(fd)
    new_attrs = old_attrs[:]
    new_attrs[3] &= ~(termios.ECHO | termios.ICANON)
    new_attrs[6][termios.VMIN] = 1
    new_attrs[6][termios.VTIME] = 0
    try:
        termios.tcsetattr(fd, termios.TCSADRAIN, new_attrs)
        yield
    finally:
        termios.tcsetattr(fd, termios.TCSAFLUSH, old_attrs)


def flush_stdin() -> None:
    """選択肢入力の前に、演出中に溜まったキー入力を破棄する"""
    if sys.stdin.isatty():
        termios.tcflush(sys.stdin, termios.TCIFLUSH)


def is_skipping_to_choice() -> bool:
    return _skip_to_choice


def is_fast_forwarding() -> bool:
    return _fast_forward


def reset_fast_forward() -> None:
    """1ノード終了ごとにEnter早送り状態をリセットする"""
    global _fast_forward
    _fast_forward = False


def reset_skip_mode() -> None:
    """選択肢到達時や強制イベント発生時にスキップ・早送りをすべて解除する"""
    global _fast_forward, _skip_to_choice
    _fast_forward = False
    _skip_to_choice = False
    flush_stdin()


def _poll_keys(timeout: float) -> None:
    """指定時間待機しつつ、Enter(早送り)やTab(次の選択肢までスキップ)を検知する"""
    global _fast_forward, _skip_to_choice

    if not sys.stdin.isatty():
        if timeout > 0:
            time.sleep(timeout)
        return

    fd = sys.stdin.fileno()
    ready, _, _ = select.select([fd], [], [], max(0.0, timeout))
    while ready:
        data = os.read(fd, 32)
        if not data:
            break
        if b"\t" in data:
            _skip_to_choice = True
        if b"\r" in data or b"\n" in data:
            _fast_forward = True
        ready, _, _ = select.select([fd], [], [], 0.0)


def wait_with_skip(seconds: float) -> None:
    """
    time.sleep() の代替関数:
    - Tab押下中: 待ち時間0で即リターン
    - Enter押下中: 待ち時間を大幅に短縮して早送り
    - 通常時: キー入力を監視しながら指定秒数待機
    """
    if seconds <= 0:
        return
    if not sys.stdin.isatty():
        time.sleep(seconds)
        return

    _poll_keys(0.0)
    if _skip_to_choice:
        return
    if _fast_forward:
        step = min(seconds * FAST_FORWARD_SCALE, FAST_FORWARD_MAX_STEP)
        _poll_keys(step)
        return

    end_time = time.monotonic() + seconds
    while True:
        remaining = end_time - time.monotonic()
        if remaining <= 0:
            break
        _poll_keys(remaining)
        if _skip_to_choice or _fast_forward:
            break
