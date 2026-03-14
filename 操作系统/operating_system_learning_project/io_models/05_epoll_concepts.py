"""
文件名: 05_epoll_concepts.py
主题: select / poll / epoll 概念差异与练习（可运行讲解脚本）

学习目标:
1. 用打印与小实验讲解 select/poll/epoll 的接口与复杂度差异（概念层面）
2. 说明 Windows 与 Linux 的差异：Windows 常用 IOCP，Linux 常用 epoll
3. 指出 Python 在不同平台下的适配与工程选择

注意:
- 本脚本为“概念讲解 + 可运行输出”，不直接调用 epoll（跨平台受限）
- 结合 03_select_demo.py 与 04_asyncio_intro.py 进行实践
"""

import platform


def explain():
    osname = platform.system()
    print("=== 多路复用概念 ===")
    print("- select: 传入 fd 集合，每次调用复制/扫描集合，存在上限与拷贝开销")
    print("- poll: 使用事件列表，不再受 fd 数量上限限制，但需要遍历返回列表")
    print("- epoll: 先注册感兴趣事件，之后事件就绪由内核推送到就绪队列，避免重复扫描")
    print("\n=== 平台差异 ===")
    print("- Linux: 常用 epoll；高并发服务器（Nginx）依赖就绪事件的高效分发")
    print("- Windows: 使用 IOCP（完成端口）提供高效异步 I/O；Python asyncio 做了适配")
    print(f"- 当前平台: {osname}")
    print("\n=== Python 生态 ===")
    print("- selectors 模块会在不同平台选择合适的实现（select/epoll/kqueue/IOCP）")
    print("- asyncio 在 Windows 使用 ProactorEventLoop（IOCP），在 Linux/macOS 使用 SelectorEventLoop")
    print("\n练习建议：")
    print("1) 运行 io_models/03_select_demo.py 感受事件驱动；")
    print("2) 运行 io_models/04_asyncio_intro.py 体验单线程处理多连接；")
    print("3) 在 Linux 上可尝试 selectors.DefaultSelector 验证底层是否使用 epoll。")


if __name__ == "__main__":
    explain()
