"""
文件名: 01_os_sys_pathlib_shutil.py
主题: 常用标准库（os / sys / pathlib / shutil）

学习目标:
1. 理解 os/sys 的定位：与操作系统/解释器交互
2. 掌握 pathlib：更推荐的路径处理方式
3. 掌握 shutil：文件/目录的高层复制、移动、打包

核心概念:
- os：环境变量、进程信息、底层 OS 接口
- sys：解释器信息、参数、模块路径、退出码
- pathlib：用对象表达路径，避免手写分隔符
- shutil：复制/移动/删除/归档等高层工具

使用场景:
- 脚本工程化：读取环境变量、处理参数、遍历目录
- 构建工具：复制产物、清理临时目录
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from shutil import copy2, rmtree


def demo_sys_os() -> None:
    print("=== 1) sys 与 os ===")
    print("sys.executable =", sys.executable)
    # [概念] sys 与 os 的角色
    # 定义：sys 暴露解释器级别信息（可执行路径、参数、模块路径等）；os 提供与操作系统交互的接口（环境变量、进程/文件等）。
    # 在此处作用：展示运行解释器路径与启动参数，读取环境变量以决定 DEBUG 开关。
    # 数据流：从 sys 读取只读信息 -> 从 os.environ 读取字符串 -> 归一化为布尔值输出。
    print("sys.argv =", sys.argv)
    print("os.name =", os.name)
    print("ENV PATH exists?", "PATH" in os.environ)

    # 真实场景：从环境变量读取配置
    debug = os.environ.get("DEBUG", "false").lower() in {"1", "true", "yes", "on"}
    print("DEBUG =", debug)


def demo_pathlib_and_shutil(project_root: Path) -> None:
    print("\n=== 2) pathlib + shutil ===")
    # [概念] pathlib（面向对象路径处理）
    # 定义：Python 3.4+ 引入的路径库，将路径封装为 Path 对象，支持 / 运算符拼接、链式调用及跨平台处理。
    # 在此处作用：基于 project_root 拼接出子目录路径，并以面向对象方式创建目录（exist_ok=True 忽略已存在错误）。
    # 数据流：Path对象 -> / 运算符重载 -> 新Path对象 -> mkdir 系统调用 -> 文件系统创建目录。
    tmp = project_root / "stdlib" / "_tmp"
    tmp.mkdir(exist_ok=True)

    src = tmp / "src.txt"
    dst = tmp / "dst.txt"
    src.write_text("hello", encoding="utf-8")

    # [概念] shutil（高级文件操作）
    # 定义：shell utilities，提供复制、移动、归档等高层文件操作接口（os 模块通常只提供底层接口）。
    # 在此处作用：使用 copy2 复制文件并保留元数据（如修改时间、权限等），比 copy() 更完整。
    # 数据流：打开 src 读取 -> 打开 dst 写入 -> 复制元数据 -> 完成复制。
    copy2(src, dst)  # copy2 会尽量保留元数据（时间戳等）
    print("copied:", dst.read_text(encoding="utf-8"))

    # 清理临时目录：注意 rmtree 会递归删除，使用前要确认路径正确
    safe_tmp = tmp / "to_delete"
    safe_tmp.mkdir(exist_ok=True)
    (safe_tmp / "a.txt").write_text("x", encoding="utf-8")
    
    # [概念] rmtree（递归删除目录树）
    # 定义：shutil.rmtree (remove tree)，递归删除目录及其下所有内容（类似 rm -rf）。
    # 在此处作用：安全地清理演示用的临时目录及其子文件。
    # 数据流：遍历目录树 -> 自底向上删除文件 -> 删除空目录 -> 根目录被删除。
    rmtree(safe_tmp)
    print("deleted dir:", safe_tmp, "exists?", safe_tmp.exists())


def common_mistakes() -> None:
    print("\n=== 常见错误示例 ===")
    # 1) 手写路径字符串导致跨平台问题：用 Path 拼接
    # 2) rmtree/delete 使用不当误删重要目录：务必在删除前打印确认路径
    # 3) 直接修改 sys.path 来“修复导入”：通常是项目结构/运行方式问题，应优先改结构或用 -m


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    demo_sys_os()
    demo_pathlib_and_shutil(project_root)
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- sys 关心解释器与参数；os 关心操作系统接口。\n"
        "- pathlib 是现代路径处理首选；shutil 提供高层文件操作。\n"
        "- 删除/移动属于破坏性操作，务必谨慎验证路径。\n"
    )


if __name__ == "__main__":
    main()
