"""示例：循环批量给多个联系人 / 群聊群发文本。"""

from wechat_desktop_automation import WeChatBot


def main():
    bot = WeChatBot().connect()

    contacts = ["文件传输助手", "张三", "项目群"]
    results = bot.messaging.broadcast(
        contacts,
        "【通知】今晚 20:00 例会，请准时参加。",
        interval=2.0,          # 每个联系人之间间隔，降低风控风险
        human_like=True,       # 慢速模拟真人输入
    )

    for contact, ok in results.items():
        print(f"{contact}: {'成功' if ok else '失败'}")


if __name__ == "__main__":
    main()
