"""顶层门面类 :class:`WeChatBot`，把五大模块组合在一起。

使用示例::

    from wechat_desktop_automation import WeChatBot

    bot = WeChatBot().connect()
    bot.messaging.send_to("文件传输助手", "你好，世界！\\n这是第二行")
    bot.files.send_file_to("文件传输助手", r"C:\\报表.xlsx")
    print(bot.sessions.list_all_sessions())
"""

from __future__ import annotations

from typing import Optional

from .files import FileSender
from .input_simulator import InputSimulator
from .messaging import Messenger
from .sessions import SessionManager
from .window import WeChatWindow


class WeChatBot:
    """微信桌面自动化统一入口。

    :param backend: pywinauto 后端，默认 ``uia``。
    :param timeout: 控件查找默认超时。
    :param min_delay / max_delay: 人性化输入的字符间延时范围（防风控）。
    """

    def __init__(
        self,
        backend: str = "uia",
        timeout: float = 10.0,
        min_delay: float = 0.02,
        max_delay: float = 0.08,
    ):
        self.window = WeChatWindow(backend=backend, timeout=timeout)
        self.inputs = InputSimulator(min_delay=min_delay, max_delay=max_delay)
        self.messaging = Messenger(self.window, self.inputs)
        self.files = FileSender(self.window, self.inputs)
        self.sessions = SessionManager(self.window, self.inputs)

    def connect(self) -> "WeChatBot":
        """连接到已登录的微信主窗口。"""
        self.window.connect()
        return self

    def launch(self, exe_path: str) -> "WeChatBot":
        """启动微信并连接（首次需手动扫码登录）。"""
        self.window.launch(exe_path)
        return self

    def activate(self) -> "WeChatBot":
        """唤起并激活窗口。"""
        self.window.activate()
        return self
