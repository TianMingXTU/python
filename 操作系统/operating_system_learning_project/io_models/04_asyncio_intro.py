"""
文件名: 04_asyncio_intro.py
主题: 事件循环与异步 I/O（高并发的基础模型）

学习目标:
1. 理解阻塞/非阻塞/同步/异步与多路复用的基本区别（概念层面）
2. 用 asyncio 演示事件循环一次处理多个连接，观察并发效果
3. 对比“一连接一线程”的扩展性问题（概念说明）

核心概念详解:
- 阻塞 I/O: 调用阻塞直到就绪/完成，线程被挂起，扩展性差
- 非阻塞 I/O: 调用立即返回，需要轮询或多路复用
- 同步/异步: 调用方是否等待完成；异步常结合回调/协程
- 多路复用: select/poll/epoll 监视多个描述符就绪事件
- 事件循环: 单线程驱动就绪事件，协程在等待 I/O 时挂起，减少线程上下文切换

相关概念:
- select/poll/epoll：接口差异与复杂度；Windows 使用 IOCP，Linux 常用 epoll
- Python asyncio：在不同平台适配不同 I/O 机制，统一协程抽象

工程意义:
- 避免“一连接一线程”的内存与切换成本，提高连接并发能力
- 结合线程池/进程池处理 CPU 密集或阻塞型任务

注意:
- 教学演示：仅在本地开启短暂服务器并发处理若干连接
- 真实服务需考虑超时/背压/异常处理/安全等
"""

import asyncio


async def handle_echo(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
    """
    协程处理单个连接：
    - 读取一行数据
    - 回显并关闭连接
    遇到 I/O 等待时让出控制权，事件循环可处理其他连接。
    """
    try:
        data = await reader.readline()
        msg = data.decode().rstrip()
        peer = writer.get_extra_info("peername")
        print(f"[server] 收到来自 {peer} 的消息: {msg}")
        writer.write((msg + "\n").encode())
        await writer.drain()
    finally:
        writer.close()
        await writer.wait_closed()


async def run_demo():
    server = await asyncio.start_server(handle_echo, "127.0.0.1", 0)
    host, port = server.sockets[0].getsockname()
    print(f"[server] 启动在 {host}:{port}")

    async def client_task(i: int):
        reader, writer = await asyncio.open_connection(host, port)
        msg = f"hello-{i}"
        writer.write((msg + "\n").encode())
        await writer.drain()
        resp = await reader.readline()
        print(f"[client-{i}] 收到回显: {resp.decode().rstrip()}")
        writer.close()
        await writer.wait_closed()

    # 并发启动多个客户端，验证单线程事件循环的并发处理能力
    clients = [asyncio.create_task(client_task(i)) for i in range(5)]
    await asyncio.gather(*clients)

    server.close()
    await server.wait_closed()
    print("[server] 已关闭")


if __name__ == "__main__":
    # 运行事件循环
    asyncio.run(run_demo())
