"""
文件名: 12_dns_nat_tls_http2_websocket_rpc_concepts.py
主题: DNS/NAT/HTTPS(TLS)/HTTP2/WebSocket/RPC 的基础概念（可运行演示 + 边界说明）

本文件用“概念 + 小演示”把分布式系统常见网络术语串成一张地图，并明确边界：
- DNS/NAT/TLS/HTTP2/WebSocket/RPC 都会改变“连接如何建立、如何路由、如何失败、如何复用”
- 这里演示的是工程关注点与调用形状，而不是完整协议栈实现（例如 TLS server 需要证书，不在此生成）

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

import socket


def demo_dns_resolution() -> None:
    print("\n=== DNS 解析演示：域名 -> IP ===")
    host = "www.example.com"
    # getaddrinfo 会触发系统的解析流程（含本地缓存/hosts/DNS）
    infos = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    # 概念：DNS Resolution Path（解析路径）与缓存
    # 定义：DNS 解析是把 domain name 映射为 IP 的过程，通常经过本地缓存/hosts 文件/递归解析器/权威 DNS，结果受 TTL 影响。
    # 作用：getaddrinfo 触发系统解析流程，并返回可能的多个候选地址（IPv4/IPv6、多 A/AAAA 记录）。
    # 关联：与冷启动延迟、故障切换速度相关；DNS 不是实时路由，缓存与 TTL 会导致切换不即时。
    # 数据流：host -> getaddrinfo 调用 OS resolver -> 可能命中缓存或发起网络查询 -> 返回 addrinfo 列表 -> 提取 IP 并打印。
    addrs = sorted({info[4][0] for info in infos})
    print("host:", host)
    print("resolved IPs:", addrs[:6], ("..." if len(addrs) > 6 else ""))
    print("架构联想：DNS 有缓存与 TTL，切换不一定即时；解析慢会导致冷启动延迟。")


def demo_nat_concept() -> None:
    print("\n=== NAT 概念（要点） ===")
    print("NAT 让多个内网主机共享一个公网 IP，通过端口映射区分连接。")
    print("影响：")
    print("- 源地址在公网侧会变成 NAT 的公网地址，真实客户端 IP 可能不可见（需要代理头或透传）。")
    print("- NAT 有连接跟踪表，连接数与超时策略会影响可用性。")
    print("- 某些场景下需要打洞/中继（P2P/实时通信），复杂度上升。")


def demo_tls_concept() -> None:
    print("\n=== TLS/HTTPS 概念（要点） ===")
    print("TLS 提供：加密、完整性、身份认证（证书）。")
    print("握手阶段会引入 RTT 与计算开销；会话复用/0-RTT 能降低成本（取决于协议版本与安全策略）。")
    print("终止位置：可以在边缘/网关终止 TLS，然后内部走明文或 mTLS（服务间双向认证）。")
    print("边界：完整 TLS server 需要证书文件；本项目不在此生成证书，以避免误导与环境差异。")


def demo_http2_concept() -> None:
    print("\n=== HTTP/2 概念（要点） ===")
    print("HTTP/1.1：同一连接通常串行处理请求（或 pipelining，但很少用），容易出现队头阻塞。")
    print("HTTP/2：在同一连接上多路复用多个 stream，请求/响应帧交错传输。")
    print("工程关注：")
    print("- 连接复用减少连接数，但也可能让不同请求共享同一个拥塞控制状态。")
    print("- 代理与网关需要正确处理流控、优先级、头压缩等。")


def demo_websocket_handshake_shape() -> None:
    print("\n=== WebSocket 升级握手的‘形状’（示意） ===")
    print("客户端发 HTTP 请求并带 Upgrade: websocket，服务端返回 101 Switching Protocols。")
    print("示意请求：")
    print("GET /chat HTTP/1.1")
    print("Host: example.com")
    print("Upgrade: websocket")
    print("Connection: Upgrade")
    print("Sec-WebSocket-Key: ...")
    print("Sec-WebSocket-Version: 13")
    print("架构联想：WebSocket 是长连接，需要心跳、反压、连接治理与灰度升级策略。")


def demo_rpc_concept() -> None:
    print("\n=== RPC 概念（要点） ===")
    print("RPC 是把网络调用抽象成‘像本地函数调用’，但它本质仍是网络：不可靠、有延迟、有部分失败。")
    print("工程要素：")
    print("- IDL/版本：接口演进与兼容")
    print("- 序列化：性能与跨语言")
    print("- 超时/重试/幂等：避免风暴与重复副作用")
    print("- 连接池/负载均衡：吞吐与稳定性")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) DNS 当成实时路由：DNS 缓存会导致切换不及时，需要配合健康检查与 TTL 策略。")
    print("2) 把 HTTPS 当成‘只要开了就安全’：证书管理、终止位置、内部明文链路都影响安全边界。")
    print("3) WebSocket 当成‘永远不断’：断线、半开连接、代理超时都会发生，需要心跳与重连策略。")
    print("4) RPC 当成本地调用：必须面对超时、部分失败、幂等与隔离。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- DNS/NAT/TLS/HTTP2/WebSocket/RPC 共同决定了：连接如何建立、如何加密、如何复用、如何失败。")
    print("- 架构师要把网络当成不可靠系统组件：用超时、幂等、反压、隔离与可观测来治理。")
    print("- 面试常问：DNS 解析流程？NAT 会改变什么？TLS 握手做了什么？HTTP/2 与 1.1 差异？WebSocket 如何建立？")


def main() -> None:
    demo_dns_resolution()
    demo_nat_concept()
    demo_tls_concept()
    demo_http2_concept()
    demo_websocket_handshake_shape()
    demo_rpc_concept()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
