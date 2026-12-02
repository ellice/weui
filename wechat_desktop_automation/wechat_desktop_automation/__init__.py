"""桌面版微信自动化工具包（Python + pywinauto）。

模块划分：

* :mod:`wechat_desktop_automation.window`   —— 窗口 / 控件通用操作
* :mod:`wechat_desktop_automation.input_simulator` —— 键鼠模拟配套功能
* :mod:`wechat_desktop_automation.messaging` —— 基础消息发送能力
* :mod:`wechat_desktop_automation.files`    —— 文件 / 图片 / 媒体发送
* :mod:`wechat_desktop_automation.sessions` —— 会话列表管理
* :mod:`wechat_desktop_automation.clipboard` —— 剪贴板（文本 / 文件）工具

顶层门面类 :class:`WeChatBot` 把以上能力组合在一起。

仅支持 Windows 平台，需先登录微信 PC 版（3.x）。
"""

from .client import WeChatBot
from .files import FileSender
from .input_simulator import InputSimulator
from .messaging import Messenger
from .sessions import SessionManager
from .window import WeChatWindow
from . import clipboard
from . import exceptions

__version__ = "0.1.0"

__all__ = [
    "WeChatBot",
    "WeChatWindow",
    "Messenger",
    "FileSender",
    "SessionManager",
    "InputSimulator",
    "clipboard",
    "exceptions",
]
