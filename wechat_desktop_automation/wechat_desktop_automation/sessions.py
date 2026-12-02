"""会话列表管理（第三部分）。

读取左侧会话列表、遍历切换会话、读取当前聊天窗口历史消息文本、
下拉加载更多历史会话，并尝试区分私聊 / 群聊。

注意：微信 PC 版的会话列表是虚拟列表（只渲染可见项），因此“读取全部会话”
需要配合滚动逐步加载。
"""

from __future__ import annotations

import time
from typing import List, Optional

from .exceptions import ControlNotFoundError
from .input_simulator import InputSimulator
from .window import WeChatWindow


class SessionManager:
    def __init__(self, win: WeChatWindow, inputs: Optional[InputSimulator] = None):
        self.win = win
        self.inputs = inputs or InputSimulator()

    # ------------------------------------------------------------------
    # 会话列表控件
    # ------------------------------------------------------------------
    def _session_list(self):
        """返回左侧会话列表控件（List 类型，标题通常为“会话”）。"""
        try:
            return self.win.wait_control(title="会话", control_type="List")
        except ControlNotFoundError:
            # 退化：取第一个 List 控件
            return self.win.wait_control(control_type="List", found_index=0)

    def list_sessions(self) -> List[str]:
        """读取当前可见的会话名称列表。"""
        lst = self._session_list()
        names: List[str] = []
        for item in lst.children(control_type="ListItem"):
            name = item.window_text()
            if name:
                names.append(name)
        return names

    def list_all_sessions(self, max_scroll: int = 30, pause: float = 0.4) -> List[str]:
        """下拉滚动会话列表，尽量加载并读取全部会话名称（去重保序）。"""
        seen: List[str] = []
        seen_set = set()
        lst = self._session_list()
        rect = lst.rectangle()
        scroll_point = (rect.mid_point().x, rect.mid_point().y)

        last_count = -1
        for _ in range(max_scroll):
            for name in self.list_sessions():
                if name not in seen_set:
                    seen_set.add(name)
                    seen.append(name)
            if len(seen) == last_count:
                break  # 没有新增，说明已到底
            last_count = len(seen)
            self.inputs.scroll(scroll_point, wheel_dist=-3)
            time.sleep(pause)
        return seen

    # ------------------------------------------------------------------
    # 切换会话
    # ------------------------------------------------------------------
    def open_session(self, name: str, timeout: float = 5.0) -> bool:
        """点击切换到指定名称的会话，成功返回 True。"""
        lst = self._session_list()
        deadline = time.time() + timeout
        while time.time() < deadline:
            for item in lst.children(control_type="ListItem"):
                if item.window_text() == name:
                    item.click_input()
                    return True
            # 未找到则下滑一屏继续找
            rect = lst.rectangle()
            self.inputs.scroll((rect.mid_point().x, rect.mid_point().y), wheel_dist=-3)
            time.sleep(0.3)
        return False

    def iter_sessions(self, names: Optional[List[str]] = None):
        """遍历会话：依次切入每个会话并 yield 其名称。"""
        names = names or self.list_all_sessions()
        for name in names:
            if self.open_session(name):
                yield name

    # ------------------------------------------------------------------
    # 历史消息
    # ------------------------------------------------------------------
    def read_history(self) -> List[str]:
        """读取当前聊天窗口消息区域的文本（UI 读取）。"""
        try:
            msg_list = self.win.wait_control(title="消息", control_type="List")
        except ControlNotFoundError:
            msg_list = self.win.wait_control(control_type="List", found_index=1)

        messages: List[str] = []
        for item in msg_list.children(control_type="ListItem"):
            text = item.window_text()
            if text:
                messages.append(text)
        return messages

    def scroll_history(self, up: bool = True, times: int = 3, pause: float = 0.3) -> None:
        """上下滚动聊天记录翻页。``up=True`` 看更早的消息。"""
        try:
            msg_list = self.win.wait_control(title="消息", control_type="List")
        except ControlNotFoundError:
            msg_list = self.win.wait_control(control_type="List", found_index=1)
        rect = msg_list.rectangle()
        point = (rect.mid_point().x, rect.mid_point().y)
        wheel = 3 if up else -3
        for _ in range(times):
            self.inputs.scroll(point, wheel_dist=wheel)
            time.sleep(pause)

    # ------------------------------------------------------------------
    # 私聊 / 群聊区分
    # ------------------------------------------------------------------
    def is_group_chat(self) -> bool:
        """粗略判断当前会话是否为群聊。

        依据：群聊标题通常带有成员数后缀，如“某某群 (23)”，
        且聊天工具栏存在“聊天信息”中的群成员区域。这里使用标题括号数字启发式。
        """
        title = self.current_title()
        if title and title.rstrip().endswith(")") and "(" in title:
            inside = title[title.rfind("(") + 1 : -1]
            return inside.isdigit()
        return False

    def current_title(self) -> str:
        """获取当前会话标题（聊天对象名称）。"""
        try:
            # 聊天区域顶部的标题，一般是一个 Text/Button
            node = self.win.find(control_type="Text", found_index=0)
            return node.window_text()
        except Exception:
            return ""
