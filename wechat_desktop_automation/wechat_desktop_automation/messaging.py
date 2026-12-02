"""基础消息发送能力（第一部分）。

依赖 :class:`~wechat_desktop_automation.window.WeChatWindow` 提供的窗口 /
控件能力，以及 :class:`~wechat_desktop_automation.input_simulator.InputSimulator`
提供的键鼠模拟能力，实现搜索好友、切入聊天、发送文本、批量群发等。
"""

from __future__ import annotations

import time
from typing import Dict, Iterable, List, Optional

from . import clipboard
from .exceptions import ContactNotFoundError, SendMessageError
from .input_simulator import InputSimulator
from .window import WeChatWindow


class Messenger:
    def __init__(self, win: WeChatWindow, inputs: Optional[InputSimulator] = None):
        self.win = win
        self.inputs = inputs or InputSimulator()

    # ------------------------------------------------------------------
    # 搜索 / 切入聊天
    # ------------------------------------------------------------------
    def search_and_open(self, keyword: str, settle: float = 1.0) -> None:
        """根据备注 / 昵称 / 群名搜索并切入聊天窗口。

        流程：点击搜索框 → 清空 → 输入关键字 → 回车选中第一个结果。
        """
        self.win.activate()
        search_box = self.win.wait_control(
            title="搜索", control_type="Edit"
        )
        search_box.click_input()
        self.clear_search()
        # 用剪贴板粘贴关键字，避免输入法 / 特殊字符问题
        clipboard.copy_text(keyword)
        self.inputs.paste()
        time.sleep(settle)
        # 回车选中首个搜索结果并进入会话
        self.inputs.enter()
        time.sleep(settle)

    def clear_search(self) -> None:
        """清空搜索框内容。"""
        try:
            search_box = self.win.find(title="搜索", control_type="Edit")
            search_box.click_input()
        except Exception:
            pass
        self.inputs.select_all()
        self.inputs.backspace()

    # ------------------------------------------------------------------
    # 输入框
    # ------------------------------------------------------------------
    def _focus_edit_box(self):
        """聚焦聊天输入框。微信输入框是会话内的 Edit 控件。"""
        try:
            edit = self.win.find(control_type="Edit", found_index=0)
            edit.click_input()
            return edit
        except Exception as err:
            raise SendMessageError("无法定位聊天输入框，请确认已进入某个会话。") from err

    def clear_input(self) -> None:
        """清空聊天输入框。"""
        self._focus_edit_box()
        self.inputs.select_all()
        self.inputs.backspace()

    # ------------------------------------------------------------------
    # 发送文本
    # ------------------------------------------------------------------
    def send_text(
        self,
        text: str,
        human_like: bool = True,
        use_clipboard: bool = False,
    ) -> None:
        """发送纯文本消息，支持换行、特殊符号、空格。

        :param use_clipboard: 为 ``True`` 时走剪贴板粘贴（适合大段文字 / 链接），
            否则逐字符模拟输入（可配合 ``human_like`` 慢速防风控）。
        """
        self._focus_edit_box()
        if use_clipboard:
            clipboard.copy_text(text)
            self.inputs.paste()
        else:
            self.inputs.type_text(text, human_like=human_like)
        time.sleep(0.2)
        self.inputs.enter()

    def send_to(self, contact: str, text: str, **kwargs) -> None:
        """搜索联系人并发送一条文本。"""
        self.search_and_open(contact)
        self.send_text(text, **kwargs)

    def send_long_text_in_chunks(
        self,
        text: str,
        chunk_size: int = 500,
        interval: float = 0.8,
        **kwargs,
    ) -> int:
        """分段发送长文本，返回发送的段数。"""
        chunks = [text[i : i + chunk_size] for i in range(0, len(text), chunk_size)]
        for chunk in chunks:
            self.send_text(chunk, **kwargs)
            time.sleep(interval)
        return len(chunks)

    # ------------------------------------------------------------------
    # 批量群发
    # ------------------------------------------------------------------
    def broadcast(
        self,
        contacts: Iterable[str],
        text: str,
        interval: float = 1.5,
        human_like: bool = True,
        use_clipboard: bool = False,
    ) -> Dict[str, bool]:
        """循环给多个联系人 / 群聊群发同一段文本。

        返回 ``{联系人: 是否成功}`` 的字典。失败不会中断整体流程。
        """
        results: Dict[str, bool] = {}
        for contact in contacts:
            try:
                self.search_and_open(contact)
                self.send_text(
                    text, human_like=human_like, use_clipboard=use_clipboard
                )
                results[contact] = True
            except Exception:
                results[contact] = False
            time.sleep(interval)
        return results

    # ------------------------------------------------------------------
    # 群聊 @ 某人
    # ------------------------------------------------------------------
    def mention(self, member_name: str, settle: float = 0.6) -> None:
        """在群聊输入框中 @ 某位成员。

        输入 @ 后微信会弹出成员列表，再输入名字并回车选中。
        """
        self._focus_edit_box()
        self.inputs.at()
        time.sleep(settle)
        self.inputs.type_text(member_name, human_like=False)
        time.sleep(settle)
        self.inputs.enter()
