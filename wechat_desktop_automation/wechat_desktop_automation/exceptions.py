"""自定义异常类型。"""


class WeChatAutomationError(Exception):
    """所有微信自动化异常的基类。"""


class WeChatNotRunningError(WeChatAutomationError):
    """未检测到正在运行的微信进程 / 主窗口。"""


class WindowNotFoundError(WeChatAutomationError):
    """找不到指定窗口。"""


class ControlNotFoundError(WeChatAutomationError):
    """在超时时间内找不到指定控件。"""


class ContactNotFoundError(WeChatAutomationError):
    """搜索不到对应的好友 / 群聊。"""


class ClipboardError(WeChatAutomationError):
    """剪贴板读写失败。"""


class SendMessageError(WeChatAutomationError):
    """发送消息失败。"""
