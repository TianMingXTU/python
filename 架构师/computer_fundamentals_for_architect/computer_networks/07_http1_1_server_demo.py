"""
文件名: 07_http1_1_server_demo.py
主题: 简化版 HTTP/1.1 server（解析请求行/头、Keep-Alive、响应）

本文件实现一个“教学版”的 HTTP/1.1 server，用最少代码把关键边界讲清楚：
- HTTP 报文在 TCP byte stream 上表达，需要显式解析请求行/headers，并用 CRLFCRLF 分隔 header 与 body
- keep-alive 使多个请求复用同一条 TCP connection，但必须配合 idle timeout/读写超时/连接回收

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。

运行后用浏览器访问：http://127.0.0.1:25021/
"""

from __future__ import annotations

import socket
import threading
import time


HOST = "127.0.0.1"
PORT = 25021


def recv_until(conn: socket.socket, marker: bytes, limit: int = 64 * 1024) -> bytes:
    buf = b""
    while marker not in buf:
        chunk = conn.recv(4096)
        # 概念：TCP Byte Stream 上的 Framing（协议分帧）
        # 定义：Framing 是在“无消息边界的字节流”上定义消息边界的方式；HTTP/1.x 用 CRLFCRLF 结束 headers，再结合 Content-Length/Transfer-Encoding 确定 body 边界。
        # 作用：这里通过不断 recv 并累积到 buf，直到出现 marker(b"\\r\\n\\r\\n")，即认为 headers 接收完毕。
        # 关联：与 TCP 粘包/拆包直接相关；真实 HTTP server 还要处理 body（Content-Length 或 chunked）以及多请求复用时的解析循环。
        # 数据流：内核 recv buffer -> conn.recv 读入 chunk -> 拼接到 buf -> 查找 marker -> 命中则返回供后续 parse_headers/partition 使用。
        if not chunk:
            break
        buf += chunk
        if len(buf) > limit:
            raise ValueError("request too large")
    return buf


def parse_headers(header_bytes: bytes) -> tuple[str, dict[str, str]]:
    lines = header_bytes.decode("iso-8859-1").split("\r\n")
    # 概念：HTTP Header Encoding（header 编码约定）
    # 定义：HTTP/1.1 的 header 字段本质是字节序列；常见实现用 ISO-8859-1 解码以保证“任意字节值可往返”，避免因 UTF-8 解码失败导致解析崩溃。
    # 作用：这里用 iso-8859-1 解码 header 区域，让解析尽量鲁棒（教学实现不处理更复杂的边界）。
    # 关联：body 的编码与 Content-Type/charset 相关；header 与 body 的解析边界由 CRLFCRLF + Content-Length 决定。
    # 数据流：header_bytes(bytes) -> decode 成 str -> split 成行 -> request_line/headers dict -> 返回给 handle_conn 决策 keep_alive 与响应构造。
    request_line = lines[0]
    headers: dict[str, str] = {}
    for line in lines[1:]:
        if not line:
            continue
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        headers[k.strip().lower()] = v.strip()
    return request_line, headers


def handle_conn(conn: socket.socket, addr: tuple[str, int]) -> None:
    with conn:
        conn.settimeout(5.0)
        # 概念：Read Timeout（读超时）
        # 定义：读超时是对 recv/读取过程设置的时间上限，避免长连接在对端断开或网络异常时占用线程资源不释放。
        # 作用：这里把单连接的空闲等待限制在 5s，超时则关闭连接并回收资源。
        # 关联：与 keep-alive 的 idle timeout/连接池回收策略一致；与上游超时传播相关（链路上每一跳都需要超时）。
        # 数据流：handle_conn 进入循环等待请求 -> recv_until 内部 recv 阻塞 -> 超过 5s 抛 socket.timeout -> 直接 return 关闭 conn。
        while True:
            try:
                raw = recv_until(conn, b"\r\n\r\n")
            except socket.timeout:
                return
            if not raw:
                return

            header_part, _, _ = raw.partition(b"\r\n\r\n")
            # 概念：CRLFCRLF 分隔符（header/body 边界）
            # 定义：HTTP/1.x 用空行（\\r\\n\\r\\n）标记 header 结束；body 是否存在以及长度由 Content-Length/Transfer-Encoding 决定。
            # 作用：这里把 raw 拆成 header_part（不含分隔符），用于 parse_headers；教学实现不处理 body。
            # 关联：如果做反向代理/网关，必须正确处理这个边界，否则会出现请求走样、请求走私(request smuggling)等安全问题。
            # 数据流：recv_until 返回含 marker 的 raw -> partition 切出 header_part -> parse_headers 产出 request_line/headers -> 决策 keep_alive/响应。
            request_line, headers = parse_headers(header_part + b"\r\n")
            parts = request_line.split()
            if len(parts) < 3:
                return
            method, path, version = parts[0], parts[1], parts[2]

            keep_alive = headers.get("connection", "").lower() != "close"
            # 概念：HTTP/1.1 Keep-Alive（连接复用）
            # 定义：Keep-Alive 指同一 TCP connection 上可承载多个 HTTP request/response（通常串行），减少握手与 TIME_WAIT。
            # 作用：这里用 Connection: close 作为显式关闭信号；否则默认保持连接继续循环读下一次请求。
            # 关联：与连接池、负载均衡的连接黏连效应、以及服务端资源回收策略有关；HTTP/2 通过多路复用进一步提高并发能力。
            # 数据流：解析 headers -> 计算 keep_alive bool -> 构造响应头 Connection -> sendall -> keep_alive=True 则继续 while 等待下一次请求。

            body = (
                f"method={method}\npath={path}\nversion={version}\n"
                f"client={addr}\nkeep_alive={keep_alive}\n"
                f"time={time.time():.3f}\n"
            ).encode("utf-8")

            resp_lines = [
                "HTTP/1.1 200 OK",
                "Content-Type: text/plain; charset=utf-8",
                f"Content-Length: {len(body)}",
                "Connection: keep-alive" if keep_alive else "Connection: close",
                "\r\n",
            ]
            conn.sendall("\r\n".join(resp_lines).encode("iso-8859-1") + body)
            # 概念：Content-Length（body 边界）
            # 定义：Content-Length 告知对端响应 body 的字节长度，使对端在 TCP 字节流上知道“读到哪里算一个响应结束”。
            # 作用：这里显式写入 Content-Length，并把 header 与 body 拼接后一次性 sendall，便于浏览器/客户端正确解析。
            # 关联：如果缺失 Content-Length，又不关闭连接，就会导致对端无法确定响应结束（解析挂起）；HTTP/1.1 的 chunked 是另一种 framing 方案。
            # 数据流：构造 resp_lines -> join 生成 header bytes -> 与 body bytes 拼接 -> sendall 写入内核 send buffer -> 客户端按 header 解析并读取 body。

            if not keep_alive:
                return


def main() -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, PORT))
        s.listen(128)
        print(f"HTTP/1.1 server listening on http://{HOST}:{PORT}/")
        print("提示：这是教学实现，真实 HTTP server 需要处理更多边界（分块传输、body 解析、并发、超时等）。")

        while True:
            conn, addr = s.accept()
            t = threading.Thread(target=handle_conn, args=(conn, addr), daemon=True)
            t.start()


if __name__ == "__main__":
    main()
