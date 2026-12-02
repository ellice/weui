"""文件、图片、媒体发送（第二部分）。

**原理**：把文件路径以 ``CF_HDROP`` 复制到剪贴板，再 ``Ctrl+V`` 粘贴到
聊天输入框，最后回车发送。这样可以绕开微信「文件」按钮弹出的系统选择
对话框（该弹窗控件难以稳定定位）。

支持：
* 本地文件发送（文档、压缩包、Excel、PDF 等）；
* 图片发送（截图、本地图片）；
* 多文件批量发送。
"""

from __future__ import annotations

import time
from typing import Iterable, List, Optional

from . import clipboard
from .exceptions import SendMessageError
from .input_simulator import InputSimulator
from .window import WeChatWindow


class FileSender:
    def __init__(self, win: WeChatWindow, inputs: Optional[InputSimulator] = None):
        self.win = win
        self.inputs = inputs or InputSimulator()

    def _focus_edit_box(self):
        try:
            edit = self.win.find(control_type="Edit", found_index=0)
            edit.click_input()
            return edit
        except Exception as err:
            raise SendMessageError("无法定位聊天输入框，请确认已进入某个会话。") from err

    def _paste_and_send(self, send: bool, settle: float) -> None:
        self._focus_edit_box()
        self.inputs.paste()
        time.sleep(settle)  # 等待微信把文件/图片加载进输入框
        if send:
            self.inputs.enter()

    def send_file(self, path: str, send: bool = True, settle: float = 1.0) -> List[str]:
        """发送单个本地文件。返回实际写入剪贴板的路径列表。"""
        paths = clipboard.copy_files([path])
        self._paste_and_send(send, settle)
        return paths

    def send_image(self, path: str, send: bool = True, settle: float = 1.0) -> List[str]:
        """发送单张本地图片 / 截图（与发送文件同理）。"""
        return self.send_file(path, send=send, settle=settle)

    def send_files(
        self,
        paths: Iterable[str],
        send: bool = True,
        settle: float = 1.2,
    ) -> List[str]:
        """多文件批量粘贴发送（一次性复制多个路径后粘贴）。"""
        written = clipboard.copy_files(list(paths))
        self._paste_and_send(send, settle)
        return written

    def send_file_to(self, contact: str, path: str, **kwargs):
        """搜索联系人并发送文件（需配合 Messenger 搜索能力的调用方传入会话）。"""
        from .messaging import Messenger

        Messenger(self.win, self.inputs).search_and_open(contact)
        return self.send_file(path, **kwargs)
