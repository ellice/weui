"""剪贴板工具。

封装文本与文件两种剪贴板写入方式：

* :func:`copy_text` —— 写入纯文本，适合大段文字 / 链接；
* :func:`copy_files` —— 以 ``CF_HDROP`` 格式写入一个或多个文件路径，
  配合 ``Ctrl+V`` 即可把文件 / 图片粘贴到微信输入框后回车发送。

这是本项目“文件 / 图片发送”的核心原理：**复制文件到剪贴板 + Ctrl+V 粘贴**，
而不是去点击微信「文件」按钮弹出的系统选择框（该弹窗控件难以稳定定位）。
"""

from __future__ import annotations

import os
import time
from typing import Iterable, List

from .exceptions import ClipboardError

try:  # pragma: no cover - 仅在 Windows 上可用
    import win32clipboard
    import win32con
    _WIN32_AVAILABLE = True
except ImportError:  # pragma: no cover
    _WIN32_AVAILABLE = False


def _ensure_win32() -> None:
    if not _WIN32_AVAILABLE:
        raise ClipboardError(
            "剪贴板操作需要 pywin32，请在 Windows 上执行 `pip install pywin32`。"
        )


def _open_clipboard(retries: int = 5, delay: float = 0.1):
    """打开剪贴板，带重试（剪贴板可能被其它进程临时占用）。"""
    last_err = None
    for _ in range(retries):
        try:
            win32clipboard.OpenClipboard()
            return
        except Exception as err:  # pragma: no cover - 环境相关
            last_err = err
            time.sleep(delay)
    raise ClipboardError(f"无法打开剪贴板: {last_err}")


def copy_text(text: str) -> None:
    """把纯文本写入剪贴板（Unicode）。"""
    _ensure_win32()
    _open_clipboard()
    try:
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardData(win32con.CF_UNICODETEXT, text)
    finally:
        win32clipboard.CloseClipboard()


def get_text() -> str:
    """读取剪贴板中的文本，没有文本时返回空串。"""
    _ensure_win32()
    _open_clipboard()
    try:
        if win32clipboard.IsClipboardFormatAvailable(win32con.CF_UNICODETEXT):
            return win32clipboard.GetClipboardData(win32con.CF_UNICODETEXT)
        return ""
    finally:
        win32clipboard.CloseClipboard()


def _build_dropfiles(paths: List[str]) -> bytes:
    """构造 ``CF_HDROP`` 需要的 DROPFILES 结构（宽字符）。"""
    import struct

    # DROPFILES 结构：pFiles(偏移), pt(POINT), fNC, fWide
    # 头部 20 字节：DWORD pFiles; POINT pt(2*LONG); BOOL fNC; BOOL fWide
    header = struct.pack("Iiiii", 20, 0, 0, 0, 1)  # fWide=1 表示宽字符
    # 文件列表以 \0 分隔，整体以额外 \0 结尾
    file_block = ("\0".join(paths) + "\0\0").encode("utf-16-le")
    return header + file_block


def copy_files(paths: Iterable[str]) -> List[str]:
    """把一个或多个文件路径以 ``CF_HDROP`` 写入剪贴板。

    返回实际写入的（已存在的）绝对路径列表。
    """
    _ensure_win32()

    abs_paths: List[str] = []
    for p in paths:
        ap = os.path.abspath(p)
        if not os.path.exists(ap):
            raise ClipboardError(f"文件不存在: {ap}")
        abs_paths.append(ap)

    if not abs_paths:
        raise ClipboardError("没有可复制的文件路径。")

    data = _build_dropfiles(abs_paths)

    _open_clipboard()
    try:
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardData(win32con.CF_HDROP, data)
    finally:
        win32clipboard.CloseClipboard()
    return abs_paths
