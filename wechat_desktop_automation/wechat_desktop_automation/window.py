"""窗口与控件通用操作（第四部分）。

负责连接 / 唤起微信主窗口，并提供通用的控件查找、等待、超时判断、
控件树导出等调试与定位能力。
"""

from __future__ import annotations

import time
from typing import List, Optional

from .exceptions import (
    ControlNotFoundError,
    WeChatNotRunningError,
    WindowNotFoundError,
)

try:  # pragma: no cover - 仅在 Windows 上可用
    from pywinauto import Application, Desktop
    from pywinauto.findwindows import ElementNotFoundError
    _PYWINAUTO_AVAILABLE = True
except ImportError:  # pragma: no cover
    _PYWINAUTO_AVAILABLE = False
    ElementNotFoundError = Exception  # type: ignore


# 微信 PC 版主窗口信息（适用于 3.x 版本）
WECHAT_PROCESS = "WeChat.exe"
WECHAT_MAIN_CLASS = "WeChatMainWndForPC"
WECHAT_WINDOW_TITLE = "微信"


class WeChatWindow:
    """微信主窗口封装。

    :param backend: pywinauto 后端，微信使用 ``uia``。
    :param timeout: 连接 / 查找控件的默认超时（秒）。
    """

    def __init__(self, backend: str = "uia", timeout: float = 10.0):
        if not _PYWINAUTO_AVAILABLE:
            raise RuntimeError(
                "pywinauto 未安装，请在 Windows 上执行 `pip install pywinauto`。"
            )
        self.backend = backend
        self.timeout = timeout
        self.app: Optional["Application"] = None
        self.window = None

    # ------------------------------------------------------------------
    # 连接 / 唤起
    # ------------------------------------------------------------------
    def connect(self) -> "WeChatWindow":
        """连接到正在运行的微信主窗口。"""
        try:
            self.app = Application(backend=self.backend).connect(
                class_name=WECHAT_MAIN_CLASS, timeout=self.timeout
            )
            self.window = self.app.window(class_name=WECHAT_MAIN_CLASS)
        except (ElementNotFoundError, Exception) as err:
            raise WeChatNotRunningError(
                "未找到正在运行的微信主窗口，请先登录微信 PC 版。"
            ) from err
        return self

    def launch(self, exe_path: str, wait: float = 10.0) -> "WeChatWindow":
        """通过可执行文件路径启动微信并连接（需要手动扫码登录）。"""
        self.app = Application(backend=self.backend).start(exe_path)
        deadline = time.time() + wait
        while time.time() < deadline:
            try:
                return self.connect()
            except WeChatNotRunningError:
                time.sleep(0.5)
        raise WindowNotFoundError("启动微信后在超时时间内未能连接主窗口。")

    def ensure_connected(self):
        if self.window is None:
            self.connect()
        return self.window

    # ------------------------------------------------------------------
    # 窗口状态
    # ------------------------------------------------------------------
    def activate(self) -> None:
        """唤起并激活（置于前台）微信窗口。"""
        win = self.ensure_connected()
        if win.is_minimized():
            win.restore()
        win.set_focus()

    def set_topmost(self, topmost: bool = True) -> None:
        """窗口置顶 / 取消置顶。"""
        win = self.ensure_connected()
        try:
            win.set_window_position(topmost=topmost)
        except Exception:
            # 退化方案：仅激活到前台
            win.set_focus()

    def minimize(self) -> None:
        self.ensure_connected().minimize()

    def restore(self) -> None:
        self.ensure_connected().restore()

    def maximize(self) -> None:
        self.ensure_connected().maximize()

    # ------------------------------------------------------------------
    # 控件查找 / 等待
    # ------------------------------------------------------------------
    def find(self, **criteria):
        """返回匹配条件的控件包装器（不保证已存在，惰性查找）。"""
        return self.ensure_connected().child_window(**criteria)

    def wait_control(
        self,
        timeout: Optional[float] = None,
        wait_for: str = "exists visible",
        **criteria,
    ):
        """等待控件出现（可见 / 可用），超时抛 :class:`ControlNotFoundError`。"""
        timeout = self.timeout if timeout is None else timeout
        ctrl = self.find(**criteria)
        try:
            ctrl.wait(wait_for, timeout=timeout)
        except Exception as err:
            raise ControlNotFoundError(
                f"等待控件超时({timeout}s): {criteria}"
            ) from err
        return ctrl

    def exists(self, timeout: float = 1.0, **criteria) -> bool:
        """判断控件是否存在（按钮是否存在等）。"""
        try:
            return self.find(**criteria).exists(timeout=timeout)
        except Exception:
            return False

    def get_text(self, **criteria) -> str:
        """获取控件文本。"""
        ctrl = self.wait_control(**criteria)
        try:
            texts = ctrl.texts()
            return "\n".join(t for t in texts if t)
        except Exception:
            return ctrl.window_text()

    def click_button(self, title: str, timeout: Optional[float] = None) -> None:
        """按标题点击任意可见按钮：更多、表情、语音、截图等。"""
        btn = self.wait_control(title=title, control_type="Button", timeout=timeout)
        btn.click_input()

    # ------------------------------------------------------------------
    # 调试：控件树
    # ------------------------------------------------------------------
    def dump_control_tree(self, depth: Optional[int] = None) -> None:
        """打印整个控件树，便于调试定位控件。"""
        self.ensure_connected().print_control_identifiers(depth=depth)

    def export_control_tree(self, path: str, depth: Optional[int] = None) -> str:
        """把控件树导出到文本文件，返回文件路径。"""
        import io
        import contextlib

        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            self.ensure_connected().print_control_identifiers(depth=depth)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(buffer.getvalue())
        return path

    def list_all_windows(self) -> List[str]:
        """列出桌面上所有可见窗口标题（调试用）。"""
        return [w.window_text() for w in Desktop(backend=self.backend).windows()]
