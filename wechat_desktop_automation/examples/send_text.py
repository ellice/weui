"""示例：搜索联系人并发送一条支持换行 / 特殊符号的文本。"""

from wechat_desktop_automation import WeChatBot


def main():
    bot = WeChatBot().connect()

    # 给“文件传输助手”发送多行文本（\n 会被转为 Shift+Enter 换行）
    bot.messaging.send_to(
        "文件传输助手",
        "你好 👋 这是第一行\n第二行：支持 @符号、空格、特殊字符 (+^%)",
        human_like=True,
    )

    # 大段文字 / 链接走剪贴板粘贴更稳定
    bot.messaging.send_to(
        "文件传输助手",
        "参考链接：https://example.com/a/very/long/path?x=1&y=2",
        use_clipboard=True,
    )


if __name__ == "__main__":
    main()
