"""
文件名: 06_pickle_zip_tar.py
主题: pickle / zipfile / tarfile（序列化与归档）

学习目标:
1. 了解 pickle 的用途与风险（安全警告非常重要）
2. 掌握 zipfile/tarfile 的基础打包与解包
3. 理解何时应该用 JSON/CSV，而不是 pickle

核心概念:
- pickle：Python 专用序列化，能保存复杂对象，但不安全
- zipfile/tarfile：归档工具，用于打包文件集合

使用场景:
- pickle：内部缓存/临时存储（仅信任数据来源）
- zip/tar：发布产物、备份、传输文件集合
"""

from __future__ import annotations

import pickle
import tarfile
import zipfile
from pathlib import Path


def demo_pickle(tmp_dir: Path) -> None:
    print("=== 1) pickle（仅用于可信数据）===")
    data = {"name": "alice", "scores": [1, 2, 3]}
    p = tmp_dir / "data.pkl"

    # [概念] Pickle Serialization（Pickle 序列化）
    # 定义：Python 特有的二进制序列化协议，能保存几乎所有 Python 对象（含函数、类实例），但不通用且不安全。
    # 在此处作用：将 data 字典序列化为二进制并写入文件。
    # 数据流：Python 对象 -> 转换为字节流 (opcode) -> 写入文件。
    p.write_bytes(pickle.dumps(data))

    # [概念] Pickle Deserialization Risk（反序列化风险）
    # 定义：pickle.loads 会按字节流中的指令构造对象，恶意构造的流可触发任意代码执行（RCE）。
    # 在此处作用：演示正常的反序列化过程。必须确保 p.read_bytes() 的来源绝对可信。
    loaded = pickle.loads(p.read_bytes())
    print("loaded =", loaded)

    print(
        "安全提醒：不要对不可信来源的 pickle 数据执行 loads()，可能执行任意代码。"
    )


def demo_zip(tmp_dir: Path) -> None:
    print("\n=== 2) zipfile ===")
    a = tmp_dir / "a.txt"
    b = tmp_dir / "b.txt"
    a.write_text("A", encoding="utf-8")
    b.write_text("B", encoding="utf-8")

    zip_path = tmp_dir / "files.zip"
    # [概念] ZipFile（Zip 归档）
    # 定义：处理 .zip 格式的归档文件，支持 DEFLATE 压缩算法。
    # 在此处作用：创建一个新的 zip 文件，并将 a.txt 和 b.txt 添加进去。
    # 数据流：打开/创建 zip -> 读取源文件内容 -> 压缩 -> 写入 zip 容器。
    with zipfile.ZipFile(zip_path, mode="w") as zf:
        zf.write(a, arcname="a.txt")
        zf.write(b, arcname="b.txt")
    print("created zip:", zip_path)

    extract_dir = tmp_dir / "zip_out"
    extract_dir.mkdir(exist_ok=True)
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(extract_dir)
    print("extracted files:", sorted(p.name for p in extract_dir.iterdir()))


def demo_tar(tmp_dir: Path) -> None:
    print("\n=== 3) tarfile ===")
    tar_path = tmp_dir / "files.tar.gz"
    # [概念] TarFile with Gzip（Tar 归档与压缩）
    # 定义：处理 .tar 归档（仅打包），配合 gzip/bz2/lzma 实现压缩（mode="w:gz"）。
    # 在此处作用：将目录下的 txt 文件打包并压缩为 .tar.gz。
    # 数据流：遍历文件 -> 添加到 tar 流 -> gzip 压缩 -> 写入磁盘。
    with tarfile.open(tar_path, mode="w:gz") as tf:
        for p in tmp_dir.glob("*.txt"):
            tf.add(p, arcname=p.name)
    print("created tar:", tar_path)


def common_mistakes() -> None:
    print("\n=== 常见坑提醒 ===")
    # 1) 把 pickle 当作跨语言数据格式：不行，优先 JSON/CSV/Parquet 等
    # 2) 忽略 pickle 安全：不可信数据不要 loads
    # 3) 解压缩时路径穿越风险：生产环境要校验解压路径（此处仅演示）


def main() -> None:
    tmp_dir = Path(__file__).resolve().parent / "_tmp"
    tmp_dir.mkdir(exist_ok=True)
    demo_pickle(tmp_dir)
    demo_zip(tmp_dir)
    demo_tar(tmp_dir)
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- pickle 很方便但有安全风险，只用于可信来源。\n"
        "- zipfile/tarfile 用于文件归档与传输。\n"
    )


if __name__ == "__main__":
    main()

