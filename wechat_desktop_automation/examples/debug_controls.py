"""示例：窗口 / 控件通用操作 —— 唤起窗口、导出控件树、点击按钮。"""

from wechat_desktop_automation import WeChatBot


def main():
    bot = WeChatBot().connect()

    # 唤起并置顶窗口
    bot.window.activate()
    bot.window.set_topmost(True)

    # 导出整个控件树到文件，便于调试定位控件
    path = bot.window.export_control_tree("control_tree.txt", depth=None)
    print("控件树已导出到：", path)

    # 判断按钮是否存在，存在则点击
    if bot.window.exists(title="表情", control_type="Button"):
        bot.window.click_button("表情")

    # 最小化 / 还原
    bot.window.minimize()
    bot.window.restore()


if __name__ == "__main__":
    main()
