"""键鼠模拟工具（第五部分：键鼠模拟配套功能）。

统一封装：

* 人性化慢速输入（随机延时，降低风控风险）；
* 常用组合快捷键：Ctrl+C/V/A、Enter、Backspace、Tab、Esc、@、表情、换行；
* 精准鼠标点击、右键、双击、拖拽滚动。

键盘底层使用 ``pywinauto.keyboard.send_keys``，鼠标使用
``pywinauto.mouse``，均不依赖具体控件，可独立使用。
"""

from __future__ import annotations

import random
import time
from typing import Tuple

try:  # pragma: no cover - 仅在 Windows 上可用
    from pywinauto.keyboard import send_keys
    from pywinauto import mouse
    _PYWINAUTO_AVAILABLE = True
except ImportError:  # pragma: no cover
    _PYWINAUTO_AVAILABLE = False

    def send_keys(*_args, **_kwargs):  # type: ignore
        raise RuntimeError("pywinauto 未安装，无法模拟键盘输入。")


# send_keys 中需要转义的特殊字符
_SPECIAL_CHARS = set("+^%~(){}[]")


def _escape(text: str) -> str:
    """转义 send_keys 的特殊字符，保证 @、符号、空格原样输入。"""
    out = []
    for ch in text:
        if ch in _SPECIAL_CHARS:
            out.append("{%s}" % ch)
        elif ch == "\n":
            out.append("{ENTER}")
        elif ch == "\t":
            out.append("{TAB}")
        else:
            out.append(ch)
    return "".join(out)


class InputSimulator:
    """键鼠模拟器。

    :param min_delay: 每个字符之间的最小延时（秒）
    :param max_delay: 每个字符之间的最大延时（秒）
    """

    def __init__(self, min_delay: float = 0.02, max_delay: float = 0.08):
        if not _PYWINAUTO_AVAILABLE:
            raise RuntimeError("pywinauto 未安装，请在 Windows 上执行 `pip install pywinauto`。")
        self.min_delay = min_delay
        self.max_delay = max_delay

    # ------------------------------------------------------------------
    # 键盘
    # ------------------------------------------------------------------
    def type_text(self, text: str, human_like: bool = True) -> None:
        """逐字符输入文本，可选人性化慢速输入防风控。

        换行使用 Shift+Enter（微信中回车=发送，换行=Shift+Enter）。
        """
        for ch in text:
            if ch == "\n":
                self.newline()
            else:
                send_keys(_escape(ch), pause=0)
            if human_like:
                time.sleep(random.uniform(self.min_delay, self.max_delay))

    def send_raw_keys(self, keys: str, pause: float = 0.02) -> None:
        """直接透传 send_keys 语法（高级用法）。"""
        send_keys(keys, pause=pause)

    # ---- 常用按键 / 组合键 ----
    def enter(self) -> None:
        """回车（在微信聊天框 = 发送）。"""
        send_keys("{ENTER}")

    def newline(self) -> None:
        """换行（Shift+Enter），不触发发送。"""
        send_keys("+{ENTER}")

    def tab(self) -> None:
        send_keys("{TAB}")

    def esc(self) -> None:
        send_keys("{ESC}")

    def backspace(self, times: int = 1) -> None:
        send_keys("{BACKSPACE %d}" % times)

    def select_all(self) -> None:
        """Ctrl+A 全选。"""
        send_keys("^a")

    def copy(self) -> None:
        """Ctrl+C 复制。"""
        send_keys("^c")

    def paste(self) -> None:
        """Ctrl+V 粘贴。"""
        send_keys("^v")

    def cut(self) -> None:
        """Ctrl+X 剪切。"""
        send_keys("^x")

    def at(self) -> None:
        """输入 @ 符号（用于群聊 @ 某人）。"""
        send_keys("@")

    def hotkey(self, keys: str) -> None:
        """发送任意组合键，例如 ``^a``、``%{F4}``。"""
        send_keys(keys)

    # ------------------------------------------------------------------
    # 鼠标
    # ------------------------------------------------------------------
    def click(self, coords: Tuple[int, int], button: str = "left") -> None:
        """在屏幕绝对坐标处单击。"""
        mouse.click(button=button, coords=coords)

    def right_click(self, coords: Tuple[int, int]) -> None:
        mouse.right_click(coords=coords)

    def double_click(self, coords: Tuple[int, int]) -> None:
        mouse.double_click(coords=coords)

    def move(self, coords: Tuple[int, int]) -> None:
        mouse.move(coords=coords)

    def scroll(self, coords: Tuple[int, int], wheel_dist: int) -> None:
        """在指定坐标滚动鼠标滚轮。

        :param wheel_dist: 正数向上翻（看更早的历史），负数向下翻。
        """
        mouse.scroll(coords=coords, wheel_dist=wheel_dist)

    def drag(
        self,
        start: Tuple[int, int],
        end: Tuple[int, int],
        button: str = "left",
    ) -> None:
        """鼠标拖拽（可用于拖动滚动条翻阅聊天记录）。"""
        mouse.press(button=button, coords=start)
        time.sleep(0.1)
        mouse.move(coords=end)
        time.sleep(0.1)
        mouse.release(button=button, coords=end)
