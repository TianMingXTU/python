"""
文件名: 02_directory_and_metadata.py
主题: 目录遍历与文件元数据读取

学习目标:
1. 遍历目录并读取文件元数据（大小、时间、inode 等）
2. 理解目录是“名称到对象(inode)的映射”（概念）
3. 观察元数据与数据读写的区别与成本
"""

import os
from pathlib import Path
import time


def list_dir_with_metadata(path="."):
    p = Path(path)
    print(f"遍历目录: {p.resolve()}")
    for entry in p.iterdir():
        try:
            st = entry.stat()
            ino = getattr(st, "st_ino", None)  # Windows 可能也有 st_ino
            print(f"- {entry.name:30} size={st.st_size:8} mtime={time.ctime(st.st_mtime)} inode={ino}")
        except PermissionError:
            print(f"- {entry.name:30} (无权限读取元数据)")


def error_example_stat_many_times(path="."):
    """
    错误示例：重复无意义的 stat 调用会增加系统调用次数，成为开销
    正确做法：缓存必要元数据或批量获取。
    """
    print("\n=== 错误示例：过度元数据读取 ===")
    p = Path(path)
    for _ in range(3):
        for entry in p.iterdir():
            _ = entry.stat()
    print("解释：频繁元数据操作可能成为瓶颈，尤其在网络文件系统上。")


if __name__ == "__main__":
    list_dir_with_metadata(".")
    error_example_stat_many_times(".")
