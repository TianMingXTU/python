"""
文件名: 04_automation_script.py
主题: 自动化脚本入门示例（批量整理文件）

学习目标:
1. 学会用 pathlib 批量操作文件（创建/重命名/遍历）
2. 理解自动化脚本的安全原则：先在临时目录演练，再对真实目录执行
3. 学会用 dry-run（演练模式）避免误操作

核心概念:
- 自动化脚本的价值：重复劳动交给程序
- 安全策略：预览变更（dry-run）、可回滚、路径白名单

使用场景:
- 批量重命名、整理下载目录、按规则归档文件
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class RenamePlan:
    # [概念] dataclass（数据类）
    # 定义：自动生成 __init__/__repr__/__eq__ 等样板代码的类装饰器；frozen=True 使实例不可变，便于在管道中安全传递。
    # 在此处作用：表达一次重命名操作的“计划”，包含源路径与目标路径。
    # 数据流：上游扫描/规划阶段产出 RenamePlan 列表 -> 下游 apply_plans 按计划执行重命名。
    src: Path
    dst: Path


def build_demo_files(tmp_dir: Path) -> None:
    tmp_dir.mkdir(parents=True, exist_ok=True)
    # [概念] pathlib（面向对象的路径 API）
    # 定义：Path 对象封装路径与常见文件系统操作，替代手写字符串拼接，跨平台友好。
    # 在此处作用：创建演示目录并清空旧文件，随后写入若干演示文件。
    for p in tmp_dir.iterdir():
        if p.is_file():
            p.unlink()
    for name in ["IMG_1.JPG", "IMG_2.JPG", "note.TXT"]:
        (tmp_dir / name).write_text("x", encoding="utf-8")


def plan_rename_images(dir_path: Path) -> list[RenamePlan]:
    plans: list[RenamePlan] = []
    images = [
        p
        for p in sorted(dir_path.iterdir())
        if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png"}
    ]
    for idx, p in enumerate(images, start=1):
        if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png"}:
            # [概念] 路径组成与重命名
            # 定义：Path.suffix 获取扩展名；with_name 在同一目录下替换文件名；lower() 统一大小写便于规范化。
            # 在此处作用：把图像统一重命名为 image_001.jpg 这类规范格式。
            dst = p.with_name(f"image_{idx:03d}{p.suffix.lower()}")
            plans.append(RenamePlan(src=p, dst=dst))
    return plans


def apply_plans(plans: list[RenamePlan], *, dry_run: bool = True) -> None:
    for plan in plans:
        if dry_run:
            # [概念] dry-run（演练模式）
            # 定义：不执行真实副作用，仅打印将要执行的操作列表，用于验证规则正确性。
            # 在此处作用：打印重命名计划，避免误操作真实文件。
            print("[dry-run]", plan.src.name, "->", plan.dst.name)
        else:
            # [概念] rename（原子重命名）
            # 定义：在同一文件系统内移动/重命名文件通常是原子操作；跨分区可能退化为复制+删除。
            # 在此处作用：按计划执行重命名。
            plan.src.rename(plan.dst)
            print("[renamed]", plan.src.name, "->", plan.dst.name)


def main() -> None:
    demo_dir = Path(__file__).resolve().parent / "_tmp" / "automation_demo"
    build_demo_files(demo_dir)

    plans = plan_rename_images(demo_dir)
    print("=== 1) 计划（dry-run）===")
    apply_plans(plans, dry_run=True)

    print("\n=== 2) 执行重命名 ===")
    apply_plans(plans, dry_run=False)

    print("\n=== 3) 执行后目录内容 ===")
    for p in sorted(demo_dir.iterdir()):
        print(" -", p.name)

    print(
        "\n=== 总结 ===\n"
        "- 自动化脚本优先加 dry-run，先预览再执行。\n"
        "- 用 pathlib 操作文件更安全、更可读。\n"
        "- 真正对真实目录运行时，建议加白名单/备份/日志。\n"
    )


if __name__ == "__main__":
    main()
