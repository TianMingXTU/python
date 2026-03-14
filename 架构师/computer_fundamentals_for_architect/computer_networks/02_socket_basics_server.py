"""
文件名: 02_socket_basics_server.py
主题: TCP socket server 基础通信（accept/recv/send）

本文件用真实 socket 演示 TCP server 的最小闭环：bind -> listen -> accept -> recv/send。
关键概念会在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。

运行方式：
- 先启动本文件：python 02_socket_basics_server.py
- 再启动 client：python 03_socket_basics_client.py
"""

from __future__ import annotations

import socket
import threading


HOST = "127.0.0.1"
PORT = 25001


def handle_conn(conn: socket.socket, addr: tuple[str, int]) -> None:
    with conn:
        # 概念：Connection Socket（连接 socket） vs Listening Socket（监听 socket）
        # 定义：Listening socket 用于 listen/accept；Connection socket 是 accept 返回的新 socket，代表一条具体 TCP connection 的端点。
        # 作用：这里的 conn 是“连接 socket”，后续 recv/sendall 都针对这条连接的字节流收发。
        # 关联：连接数上限与 fd/内核缓冲/线程模型相关；与 keep-alive、连接池、TIME_WAIT 等概念共同影响资源占用。
        # 数据流：accept() 从监听 socket 取出一个已建立的连接 -> 返回 conn/addr -> handle_conn 在独立执行路径里消费这条连接。
        print("client connected:", addr)
        while True:
            data = conn.recv(4096)
            # 概念：TCP Byte Stream（字节流）与 recv
            # 定义：TCP 提供的是有序字节流，不保留应用层消息边界；recv 只是“从内核接收缓冲读出当前可用字节”。
            # 作用：这里把最多 4096 字节从内核缓冲读到用户态变量 data，作为本次处理的输入。
            # 关联：与粘包/拆包（message framing）相关；与 blocking/non-blocking/IO multiplexing 决定线程是否在 recv 阻塞。
            # 数据流：网卡收到 -> 内核协议栈重组 -> 放入 socket recv buffer -> conn.recv 拷贝到用户态 data -> 业务处理/回写。
            if not data:
                print("client closed:", addr)
                return
            print("recv:", data)
            conn.sendall(b"echo:" + data)
            # 概念：sendall 与 Backpressure（反压）
            # 定义：sendall 会尝试把全部数据写入内核发送缓冲；若缓冲满，会阻塞或触发异常（取决于 blocking/timeout）。
            # 作用：把 echo 响应写回客户端，形成 request/response 闭环。
            # 关联：与 socket send buffer、大量慢客户端、以及服务端线程/协程资源占用相关；与 timeout 策略共同决定稳定性。
            # 数据流：用户态拼接响应 -> 写入内核 send buffer -> 由 TCP 拆分成 segment -> 发送 -> 对端 ACK 驱动窗口前进。


def main() -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        # 概念：Listening Socket（监听 socket）
        # 定义：监听 socket 是处于 LISTEN 状态的 socket，用来接受新的 TCP 连接请求（SYN 到来后进入队列）。
        # 作用：这里创建监听 socket s，后续 bind/listen/accept 都围绕它建立“连接入口”。
        # 关联：与端口(port)占用、backlog 队列、SYN flood/半连接队列保护等概念相关。
        # 数据流：创建 socket -> 内核分配 fd/结构 -> bind 把 (ip,port) 绑定到该 socket -> listen 进入监听状态 -> accept 取出连接。
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        # 概念：SO_REUSEADDR（地址复用）
        # 定义：允许在某些情况下复用本地地址/端口（常见于服务重启时绕过 TIME_WAIT 的限制，细节与平台相关）。
        # 作用：让开发/教学时重启 server 不容易因端口占用失败。
        # 关联：与 TIME_WAIT、端口回收、连接生命周期相关；生产环境需要理解其语义差异，避免误用导致端口抢占风险。
        # 数据流：setsockopt 写入内核 socket option -> 内核在 bind/listen 决策时参考该选项。
        s.bind((HOST, PORT))
        # 概念：bind（绑定地址）
        # 定义：bind 把 socket 与本地 (ip, port) 绑定，声明“这个端口由我来接收连接/数据”。
        # 作用：把监听入口固定到 HOST:PORT，客户端 connect 必须命中该地址才能建立连接。
        # 关联：与端口多路复用（port demux）相关；一台机器上多个服务通过不同 port 区分。
        # 数据流：用户态传入 (HOST,PORT) -> 内核登记端口占用 -> 后续到达该端口的 SYN/数据报被分发到该 socket。
        s.listen(128)
        # 概念：listen/backlog（连接队列容量）
        # 定义：listen 将 socket 置为监听状态；backlog 表示内核为该监听 socket 维护的连接队列容量上限（具体拆分为半连接/全连接队列依赖实现）。
        # 作用：为突发连接留出缓冲区，避免瞬时连接风暴直接把客户端打成连接失败。
        # 关联：与三次握手、SYN backlog、accept 速度、线程/进程模型直接相关；accept 慢会导致队列堆积与连接失败。
        # 数据流：listen(backlog) -> 内核建立队列 -> 新连接到来进入队列 -> accept() 从队列取出一个已完成握手的连接。
        print(f"TCP server listening on {HOST}:{PORT}")
        print("提示：TCP 是字节流协议，应用层需要自己定义消息边界（长度前缀/分隔符/固定长度等）。")

        while True:
            conn, addr = s.accept()
            # 概念：accept（从队列取连接）
            # 定义：accept 从监听 socket 的“已完成握手队列”取出一条连接，并返回新的连接 socket。
            # 作用：把“新连接事件”转换为“可读写的连接对象 conn”，交给业务处理。
            # 关联：与 backlog/握手状态机相关；accept 的处理能力不足会放大排队与超时，最终表现为连接失败或尾延迟飙升。
            # 数据流：客户端 connect 发起握手 -> 内核完成握手并入队 -> server accept 取出 -> 返回 (conn, addr) -> 后续 recv/send。
            t = threading.Thread(target=handle_conn, args=(conn, addr), daemon=True)
            # 概念：Thread-per-Connection（每连接一线程）模型
            # 定义：为每条连接分配一个线程处理 IO；实现简单但线程数随连接线性增长。
            # 作用：这里用线程并发处理多个连接，避免一个连接阻塞影响其他连接。
            # 关联：与 OS scheduling、context switch、内存栈开销相关；高并发场景常用 IO multiplexing/asyncio 替代以降低线程数。
            # 数据流：accept 返回 conn -> 创建线程并传入 conn -> 线程在 handle_conn 中 recv/send -> 主线程继续 accept 新连接。
            t.start()


if __name__ == "__main__":
    main()
