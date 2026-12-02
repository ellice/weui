"""示例：发送本地文件 / 图片 / 多文件批量发送。

原理：复制文件路径到剪贴板 + Ctrl+V 粘贴到输入框后回车发送。
"""

from wechat_desktop_automation import WeChatBot


def main():
    bot = WeChatBot().connect()

    # 进入某个会话
    bot.messaging.search_and_open("文件传输助手")

    # 发送单个文件（文档 / Excel / PDF / 压缩包等）
    bot.files.send_file(r"C:\\Users\\me\\Desktop\\报表.xlsx")

    # 发送单张图片 / 截图
    bot.files.send_image(r"C:\\Users\\me\\Pictures\\screenshot.png")

    # 多文件批量发送
    bot.files.send_files(
        [
            r"C:\\Users\\me\\Desktop\\a.pdf",
            r"C:\\Users\\me\\Desktop\\b.zip",
            r"C:\\Users\\me\\Pictures\\c.jpg",
        ]
    )


if __name__ == "__main__":
    main()
