"""
文件名: 01_layering_ip_port_socket.py
主题: 网络分层思想 + IP/端口/socket 基础（分布式系统的第一性原理）

本文件用可运行的小演示，把“网络分层 / IP / port / socket / four-tuple”这些概念落到代码级直觉：
- 你在 Python 里创建的 socket，本质是“进程持有的句柄”；收发逻辑真正发生在 OS kernel 的网络栈里
- TCP connection 在工程上常用 four-tuple 标识；连接数、端口、NAT、代理都会影响这个标识与资源占用

注释约定：关键概念在代码行之后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

import socket


def demo_layering_summary() -> None:
    print("\n=== 网络分层思想（要点） ===")
    print("应用层：HTTP/RPC/自定义协议（你真正要解决的业务语义）")
    print("传输层：TCP/UDP（可靠性、顺序、拥塞控制、端口）")
    print("网络层：IP（路由、跨网络转发）")
    print("链路层：以太网/Wi-Fi（同一链路内的传输）")
    print("架构联想：分层让你可以‘只在需要时下潜’，但必须知道下层约束与代价。")


def demo_socket_api_intuition() -> None:
    print("\n=== socket API 直觉：应用如何用内核网络栈 ===")
    # 创建一个 TCP socket（还没连接）
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # 概念：socket（句柄）与 OS kernel network stack（内核网络栈）
    # 定义：socket 是应用层对网络端点的抽象句柄；其背后由 OS kernel 维护连接状态、缓冲区、协议状态机等。
    # 作用：这里创建一个 TCP socket 对象 s，后续对 s 的 connect/send/recv 会触发系统调用进入内核网络栈。
    # 关联：socket 是应用层与传输层(TCP/UDP)之间的边界；与 IO model（blocking/non-blocking/select）共同决定并发模型。
    # 数据流：Python 创建 s -> OS 分配 fd/内核结构 -> 后续 API 调用封装参数 -> 进入内核 -> 由协议栈处理并把数据写入/读出缓冲。
    try:
        print("socket created:", s)
        print("解释：socket 是进程持有的句柄，真实收发由内核完成。")
        print("后续通过 connect/bind/listen/accept/send/recv 等系统调用进入内核网络栈。")
    finally:
        s.close()
        # 概念：File Descriptor (fd) 与资源回收
        # 定义：fd 是 OS 分配给进程的整数句柄，用于标识打开的文件/网络连接等内核对象。
        # 作用：close 会释放 fd 以及其关联的内核资源（缓冲区、连接状态）；避免连接泄漏导致 fd 耗尽。
        # 关联：与连接数上限、TIME_WAIT、连接池管理相关；代理/网关常因泄漏或超时配置不当耗尽资源。
        # 数据流：Python 调用 close -> 触发系统调用 close(fd) -> 内核减少引用计数并释放对象/触发协议收尾 -> 资源归还系统。


def demo_four_tuple_concept() -> None:
    print("\n=== 四元组（连接标识）概念 ===")
    print("TCP 连接通常由四元组唯一标识：src_ip, src_port, dst_ip, dst_port")
    print("架构联想：连接复用(Keep-Alive)、NAT、负载均衡、代理都会影响四元组与连接管理。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 只会调 HTTP，不懂 TCP：很多超时/重试/连接耗尽问题必须下潜到 TCP 才能解释。")
    print("2) 把网络当成可靠管道：网络会丢包、乱序、抖动、半开连接，分布式系统必须容错。")
    print("3) 忽略连接与端口资源：连接数本质是资源占用，‘无限长连接’会耗尽 fd/内存。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- 分层不是为了背模型，而是为了定位问题：问题在应用语义、传输可靠性，还是路由？")
    print("- socket 是应用与内核网络栈的边界：这里的调用与缓冲决定延迟与吞吐。")
    print("- 面试常问：端口是什么？TCP 连接如何标识？NAT 会改变什么？")


def main() -> None:
    demo_layering_summary()
    demo_socket_api_intuition()
    demo_four_tuple_concept()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
