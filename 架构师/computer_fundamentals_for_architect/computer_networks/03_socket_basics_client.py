"""
文件名: 03_socket_basics_client.py
主题: TCP socket client 基础通信（connect/recv/send + 超时）

本文件用真实 socket 演示 TCP client 的最小闭环：connect -> send/recv -> close，并把 timeout 放进代码里。
关键概念会在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。

运行前先启动 server：python 02_socket_basics_server.py
"""

from __future__ import annotations

import socket
import time


HOST = "127.0.0.1"
PORT = 25001


def main() -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as c:
        # 概念：Client Socket（客户端 socket）
        # 定义：客户端 socket 是主动发起 connect 的端点，内核会为其分配临时源端口(ephemeral port)并维护连接状态。
        # 作用：这里创建 c 作为后续 connect/send/recv 的载体。
        # 关联：与 four-tuple（src_ip/src_port/dst_ip/dst_port）直接相关；也与 NAT 映射、连接池复用有关。
        # 数据流：创建 socket -> 内核分配 fd -> connect 时选择源端口并进入握手 -> 建立后在 c 上收发字节流。
        c.settimeout(2.0)
        # 概念：timeout（超时）
        # 定义：timeout 是对阻塞型网络调用设置的时间上限，避免线程/协程永久等待。
        # 作用：让 connect/recv 等操作在 2s 内未完成时抛异常，从而把“不确定等待”变为“可控失败”。
        # 关联：与 retry/backoff、幂等(idempotency)是同一套鲁棒性设计；超时配置不当会引发重试风暴或资源泄漏。
        # 数据流：settimeout 写入 socket option -> 后续阻塞调用进入内核等待 -> 超过阈值返回超时错误 -> 用户态捕获处理。
        c.connect((HOST, PORT))
        # 概念：connect（三次握手的用户态入口）
        # 定义：connect 是客户端请求建立 TCP connection 的系统调用入口；底层会触发三次握手并建立协议状态机。
        # 作用：把客户端与 server 的 HOST:PORT 绑定成一条可收发的连接。
        # 关联：与握手 RTT 成本、短连接/长连接策略、TIME_WAIT 与端口耗尽问题相关。
        # 数据流：connect -> 发送 SYN -> 接收 SYN+ACK -> 发送 ACK -> 连接进入 ESTABLISHED -> 应用开始 send/recv。
        print(f"connected to {HOST}:{PORT}")

        for msg in [b"hello", b"world", b"bye"]:
            start = time.perf_counter()
            c.sendall(msg)
            # 概念：sendall（全量写入）
            # 定义：sendall 保证把给定字节序列全部写入内核发送缓冲（必要时多次 send），否则抛异常。
            # 作用：把本次消息作为字节流写出；注意这并不等于“对端一次 recv 就读到同样边界”的消息。
            # 关联：与 TCP byte stream（无消息边界）相关；与 Nagle/缓冲策略、拥塞控制共同影响延迟与吞吐。
            # 数据流：用户态 msg -> 写入内核 send buffer -> TCP 分段发送 -> 对端 ACK -> 发送窗口推进。
            data = c.recv(4096)
            # 概念：recv（从接收缓冲读取）
            # 定义：recv 从内核接收缓冲读出当前可用字节；返回的边界与对端 sendall 的边界无必然对应关系。
            # 作用：读取 server 的 echo 响应作为本次 request 的输出。
            # 关联：与协议 framing 相关（长度前缀/分隔符）；与 timeout 配置决定读阻塞行为与失败语义。
            # 数据流：对端 send -> 网络传输 -> 本端内核重组并入 recv buffer -> c.recv 拷贝到用户态 data -> 计算 RTT/打印。
            cost = time.perf_counter() - start
            print(f"send={msg!r}, recv={data!r}, rtt~={cost:.6f}s")

        print("done")


if __name__ == "__main__":
    main()
