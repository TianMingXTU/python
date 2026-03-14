"""
文件名: 01_open_modes_text_binary.py
主题: 文件操作基础（open、r/w/a/b、文本与二进制）

学习目标:
1. 理解 open 的常见模式：r/w/a 与 b 的含义
2. 理解文本模式编码（encoding）与换行处理
3. 学会写“安全且可维护”的文件读写代码

核心概念:
- 文本模式（默认）：读写 str，需要指定/理解 encoding
- 二进制模式（'b'）：读写 bytes，适合图片/压缩包等
- 模式区别：
  - 'r' 读（文件必须存在）
  - 'w' 写（存在则覆盖，不存在则创建）
  - 'a' 追加（写到末尾）

使用场景:
- 读配置/日志：文本模式 + utf-8
- 处理二进制：图片、音频、压缩文件、协议报文
"""

from __future__ import annotations

from pathlib import Path


def write_and_read_text(path: Path) -> None:
    print("=== 1) 文本模式：写入与读取 ===")

    content = "第一行\n第二行\n"

    # 建议总是写明 encoding：跨平台更稳定
    # [概念] text mode（文本模式）与 encoding（编码）
    # 定义：文本模式下文件内容在 Python 内部以 str 表示，读写时会按指定编码在 str 与 bytes 间转换。
    # 在此处作用：write_text/read_text 使用 utf-8 编码写入/读取，保证在不同系统上结果一致且不乱码。
    # 关联：
    # - newline translation：文本模式下某些平台会自动转换换行符（如 Windows 的 \r\n 与 \n）。
    # 数据流：content(str) -> encode 为 utf-8 bytes 写入磁盘 -> read_text 读出 bytes -> decode 为 str -> 赋给 read_back 并打印 repr 以展示换行符。
    path.write_text(content, encoding="utf-8")
    read_back = path.read_text(encoding="utf-8")
    print("read_back =", repr(read_back))


def write_and_read_binary(path: Path) -> None:
    print("\n=== 2) 二进制模式：写入与读取 ===")

    data = bytes([0, 1, 2, 255])
    # [概念] binary mode（二进制模式）
    # 定义：二进制模式直接读写 bytes，不做任何编码/换行转换；适合图片、视频、压缩包、网络报文等。
    # 在此处作用：write_bytes/read_bytes 保证写入与读出完全一致，len(read_back) 反映真实字节数。
    # 关联：处理文本时不要用二进制模式硬编码 decode('utf-8', errors='ignore')，容易掩盖问题。
    # 数据流：data(bytes) -> write_bytes 原样写入文件 -> read_bytes 再按原样读出到 read_back -> 打印内容与长度。
    path.write_bytes(data)
    read_back = path.read_bytes()
    print("read_back =", read_back, "len =", len(read_back))


def open_modes_demo(tmp_dir: Path) -> None:
    print("\n=== 3) open 模式：w 覆盖、a 追加 ===")

    p = tmp_dir / "demo.txt"
    # [概念] file mode 'w'（写入覆盖）
    # 定义：模式 "w" 在打开时会截断已有文件（清空为 0 字节），再从头写入；不存在则创建新文件。
    # 在此处作用：第一次写入 "first\n" 时，若文件存在会被清空，只保留新内容。
    # 数据流：p.open("w") -> 内核创建/截断文件 -> write("first\n") -> 关闭。
    with p.open("w", encoding="utf-8") as f:
        f.write("first\n")
    # [概念] file mode 'a'（追加）
    # 定义："a" 会在文件末尾追加内容，不会截断已有数据；若文件不存在则创建。
    # 在此处作用：第二次写入 "second\n" 时，光标位于末尾，实现日志式追加。
    # 关联：日志/追加记录通常使用 "a" 模式，避免历史数据被覆盖。
    # 数据流：p.open("a") -> 文件指针移动到末尾 -> write("second\n") -> 关闭 -> p.read_text 读出两行。
    with p.open("a", encoding="utf-8") as f:
        f.write("second\n")
    print("file content:\n" + p.read_text(encoding="utf-8"))


def common_mistakes() -> None:
    print("\n=== 常见错误示例 ===")

    # 1) 忘记关闭文件句柄：可能导致资源泄漏或写入未 flush
    # 正确：用 with（下一节会更系统讲）

    # 2) 不指定 encoding：在不同机器上可能出现乱码或解码失败


def main() -> None:
    tmp_dir = Path(__file__).resolve().parent / "_tmp"
    tmp_dir.mkdir(exist_ok=True)

    write_and_read_text(tmp_dir / "hello.txt")
    write_and_read_binary(tmp_dir / "data.bin")
    open_modes_demo(tmp_dir)
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- 文本模式读写 str，要关注 encoding；二进制模式读写 bytes。\n"
        "- 'w' 会覆盖文件；'a' 会追加。\n"
        "- 建议用 Path 的 read_text/write_text/read_bytes/write_bytes 简化 IO。\n"
    )


if __name__ == "__main__":
    main()
