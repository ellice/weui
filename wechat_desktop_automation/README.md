# 桌面版微信自动化（Python + pywinauto）

基于 **Python + pywinauto（uia 后端）** 的微信 PC 版（3.x）桌面自动化工具库，
通过 UI Automation 定位控件、模拟键鼠和剪贴板操作，实现消息、文件发送与会话管理。

> ⚠️ 仅支持 **Windows** 平台，需要先登录微信 PC 版。本工具仅用于个人效率辅助，
> 请遵守微信使用条款，注意控制频率以降低风控风险。

## 安装

```bash
pip install -r requirements.txt
```

依赖：`pywinauto`、`pywin32`、`comtypes`、`Pillow`。

## 快速开始

```python
from wechat_desktop_automation import WeChatBot

bot = WeChatBot().connect()              # 连接已登录的微信主窗口
bot.messaging.send_to("文件传输助手", "你好，世界！\n第二行")
bot.files.send_file_to("文件传输助手", r"C:\报表.xlsx")
print(bot.sessions.list_all_sessions())
```

## 功能模块

目录结构与需求的五大部分一一对应：

| 模块 | 文件 | 对应能力 |
| --- | --- | --- |
| 窗口与控件 | `window.py` | 第四部分：唤起/置顶/最小化、等待控件、超时与异常、导出控件树、点击按钮、判断按钮存在、清空输入 |
| 键鼠模拟 | `input_simulator.py` | 第五部分：慢速人性化输入、Ctrl+C/V/A、Enter、Backspace、Tab、Esc、@、换行；精准点击/右键/双击/拖拽滚动 |
| 基础消息 | `messaging.py` | 第一部分：搜索好友/群聊切入会话、发送文本（换行/特殊符号/空格）、回车发送、分段长文本、批量群发、@成员、剪贴板粘贴发送 |
| 文件媒体 | `files.py` | 第二部分：本地文件/图片/多文件剪贴板粘贴发送 |
| 会话管理 | `sessions.py` | 第三部分：读取会话列表、遍历切换、读取历史消息文本、下拉滚动加载、区分私聊/群聊 |
| 剪贴板 | `clipboard.py` | 文本与 `CF_HDROP` 文件写入剪贴板 |

## 各部分说明

### 一、基础消息发送能力
- `messaging.search_and_open(keyword)`：按备注/昵称/群名搜索并切入聊天窗口。
- `messaging.send_text(text, human_like=, use_clipboard=)`：发送纯文本，`\n` 自动转 `Shift+Enter` 换行；`use_clipboard=True` 适合大段文字/链接。
- `messaging.send_long_text_in_chunks(text, chunk_size=)`：分段发送长文本。
- `messaging.broadcast(contacts, text, interval=)`：循环批量群发，返回每个联系人的成功状态。
- `messaging.mention(member_name)`：群聊 @ 某人。
- 快捷键：见 `input_simulator.py`（`@`、表情、换行、Tab、Esc 等组合键）。

### 二、文件、图片、媒体发送
原理：**复制文件路径到剪贴板（`CF_HDROP`）+ `Ctrl+V` 粘贴到输入框 + 回车发送**，
绕开难以定位的系统「文件选择」弹窗。

- `files.send_file(path)` / `files.send_image(path)` / `files.send_files([...])`。

### 三、会话列表管理
- `sessions.list_sessions()` / `sessions.list_all_sessions()`（下拉滚动加载更多）。
- `sessions.open_session(name)` / `sessions.iter_sessions()` 遍历切换。
- `sessions.read_history()` 读取当前聊天窗口消息文本。
- `sessions.scroll_history(up=)` 上下翻页；`sessions.is_group_chat()` 区分私聊/群聊。

### 四、窗口与控件通用操作
- `window.activate()` / `set_topmost()` / `minimize()` / `restore()` / `maximize()`。
- `window.wait_control(...)` 等待控件（含超时与异常）。
- `window.dump_control_tree()` / `export_control_tree(path)` 调试定位。
- `window.click_button(title)` / `window.exists(...)` / `window.get_text(...)`。

### 五、键鼠模拟配套功能
- 键盘：`type_text(human_like=)`、`enter/newline/tab/esc/backspace/select_all/copy/paste/cut/at/hotkey`。
- 鼠标：`click/right_click/double_click/move/scroll/drag`。
- 通过 `min_delay/max_delay` 控制输入延时，模拟真人慢速输入防风控。

## 示例

见 `examples/` 目录：

- `send_text.py`：发送文本（换行、特殊符号、链接）。
- `batch_send.py`：批量群发。
- `send_files.py`：发送文件 / 图片 / 多文件。
- `read_sessions.py`：读取/遍历会话与历史消息。
- `debug_controls.py`：窗口操作与控件树导出。

## 控件定位说明

微信版本不同，控件标题/层级可能变化。遇到定位失败时：

1. 运行 `examples/debug_controls.py` 导出 `control_tree.txt`；
2. 根据实际的 `title` / `control_type` / `auto_id` 调整各模块中的查找条件；
3. 会话列表与消息列表为虚拟列表，读取“全部”需配合滚动。
