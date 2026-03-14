"""
文件名: 02_with_and_pathlib.py
主题: with 上下文管理 + 路径处理（pathlib）

学习目标:
1. 理解 with 的价值：确保资源释放（文件/锁/连接）
2. 掌握 pathlib 的常用操作：拼路径、遍历、创建目录
3. 学会写跨平台路径代码（不要手写字符串拼路径）

核心概念:
- 上下文管理协议：__enter__/__exit__（异常也能正确清理）
- pathlib.Path：面向对象的路径 API，更可读、更安全

使用场景:
- 文件读写：with open(...) as f
- 锁/数据库连接：with lock / with session
- 批量处理：遍历目录、按后缀筛选文件
"""

from __future__ import annotations

from pathlib import Path


def write_lines(path: Path, lines: list[str]) -> None:
    # [概念] context manager（上下文管理器）与 with 语句
    # 定义：实现了 __enter__/__exit__ 的对象称为上下文管理器；with 在进入时调用 __enter__，离开（正常/异常）时调用 __exit__ 做清理。
    # 在此处作用：path.open(...) 返回的文件对象实现了上下文管理协议；with 块结束时会自动关闭文件句柄，即使写入过程中抛异常也能正确释放。
    # 关联：
    # - try/finally 等价形式：with 本质是 try/finally 的语法糖，语义更明确且不易遗漏关闭。
    # 数据流：进入 with -> 调用 f.__enter__ 打开文件并返回句柄 -> for 循环写入多行 -> 离开 with 块时调用 f.__exit__，关闭文件。
    with path.open("w", encoding="utf-8") as f:
        for line in lines:
            f.write(line + "\n")


def read_lines(path: Path) -> list[str]:
    with path.open("r", encoding="utf-8") as f:
        # [概念] line iteration（按行迭代）
        # 定义：文件对象是可迭代的，for line in f 会逐行读取，适合处理大文件时流式消费。
        # 在此处作用：一行一行读取内容并去掉行尾换行符，返回干净的字符串列表。
        # 数据流：with 打开文件 -> 迭代每行 line -> rstrip("\n") 去掉尾部换行 -> 收集到列表并返回。
        return [line.rstrip("\n") for line in f]


def pathlib_demo(project_root: Path) -> None:
    print("=== 1) pathlib：路径拼接与遍历 ===")

    tmp_dir = project_root / "files" / "_tmp"
    # [概念] Path join（路径拼接运算）
    # 定义：Path 对象重载了 / 运算符，用于跨平台地拼接子路径；内部会根据操作系统选择正确的分隔符。
    # 在此处作用：项目根 + "files" + "_tmp" 组合出临时目录路径，而不需要手写 "files/_tmp" 字符串。
    # 关联：避免硬编码 "\\" 或 "/"，提高在 Windows/Linux/macOS 上的可移植性。
    # 数据流：project_root(Path) / "files" / "_tmp" -> 生成新的 Path 对象 tmp_dir。
    tmp_dir.mkdir(exist_ok=True)

    file_path = tmp_dir / "lines.txt"
    write_lines(file_path, ["a", "b", "c"])
    print("read back =", read_lines(file_path))

    # 遍历目录：按后缀筛选
    # [概念] Path.rglob（递归通配符遍历）
    # 定义：Path.rglob("pattern") 递归遍历当前目录及子目录，返回匹配通配符的 Path 迭代器。
    # 在此处作用：查找项目根目录下所有以 .py 结尾的文件，统计数量并展示前若干个相对路径。
    # 关联：
    # - lazy iteration：rglob 返回迭代器，只有在遍历时才实际访问文件系统；这里用 sorted(...) 一次性收集。
    # 数据流：project_root.rglob("*.py") 产生所有 Python 文件 Path -> sorted 收集到列表 py_files -> 打印数量与前 5 个条目。
    py_files = sorted(project_root.rglob("*.py"))
    print("项目内 .py 文件数量 =", len(py_files))
    print("前 5 个：")
    for p in py_files[:5]:
        print(" -", p.relative_to(project_root))


def common_mistakes() -> None:
    print("\n=== 常见错误示例 ===")

    # 1) 手写路径分隔符：
    # bad: "a\\b\\c" 或 "a/b/c"（跨平台会出问题）
    # good: Path("a") / "b" / "c"

    # 2) 忘记处理编码：跨平台/跨团队时很容易遇到乱码


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    pathlib_demo(project_root)
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- with 能保证资源正确释放，异常也不怕。\n"
        "- pathlib 能写出跨平台且可读的路径代码。\n"
        "- 遍历目录用 rglob/glob，组合过滤条件更清晰。\n"
    )


if __name__ == "__main__":
    main()
