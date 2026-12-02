"""示例：会话列表管理 —— 读取 / 遍历 / 读历史消息 / 区分私聊群聊。"""

from wechat_desktop_automation import WeChatBot


def main():
    bot = WeChatBot().connect()

    # 读取左侧全部会话（自动下拉滚动加载）
    all_sessions = bot.sessions.list_all_sessions()
    print(f"共 {len(all_sessions)} 个会话：")
    for name in all_sessions:
        print("  -", name)

    # 遍历会话并读取每个会话的历史消息文本
    for name in bot.sessions.iter_sessions(all_sessions[:5]):
        kind = "群聊" if bot.sessions.is_group_chat() else "私聊"
        history = bot.sessions.read_history()
        print(f"\n[{kind}] {name} 最近 {len(history)} 条消息：")
        for line in history[-5:]:
            print("   ", line)


if __name__ == "__main__":
    main()
