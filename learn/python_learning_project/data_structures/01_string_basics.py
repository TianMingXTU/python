"""
文件名: 01_string_basics.py
主题: 字符串（索引/切片/格式化/常用方法）

学习目标:
1. 掌握字符串的索引与切片，并理解“左闭右开”的设计
2. 掌握常见格式化方式：f-string / format / %
3. 熟悉常用字符串方法，并能在真实场景中选择合适方法

核心概念:
- str 是不可变类型：任何“修改”都会创建新字符串
- 切片语法 s[start:stop:step]：stop 不包含在结果里（左闭右开）
- 格式化：f-string（推荐）/ format（兼容）/ %（历史）

使用场景:
- 解析与清洗输入：strip/split/replace
- 构建日志与报错信息：f-string
- 处理文件名/URL/标识符：startswith/endswith/find
"""

from __future__ import annotations


def demo_index_and_slice() -> None:
    print("=== 1) 索引与切片 ===")
    s = "Python字符串"
    # [概念] indexing（索引）与 negative index（负索引）
    # 定义：s[i] 取第 i 个字符；负索引从末尾倒数（-1 是最后一个）。
    # 在此处作用：演示字符串按“字符序列”访问；对中文字符同样按 Unicode code point 序列索引。
    # 关联：
    # - immutability：索引只能读取，不能用于原地修改字符（str 不可变）。
    # 数据流：索引表达式从字符串对象读取位置 i 的字符 -> 创建长度为 1 的新 str 作为结果 -> print 输出。
    print("s[0] =", s[0])
    print("s[-1] =", s[-1], "（负索引：从尾部开始）")

    # [概念] slicing（切片，左闭右开）
    # 定义：s[start:stop:step] 返回子序列；stop 不包含在结果中（左闭右开）。
    # 在此处作用：用 stop 不包含的规则，让长度与边界计算更自然：len(s[a:b]) == b-a，拼接时也更容易不重不漏。
    # 关联：
    # - range：range(a, b) 也使用左闭右开，形成一致的“区间表达”心智模型。
    # 数据流：切片计算出 start/stop/step -> 在底层按步长遍历并拷贝对应字符 -> 生成新 str 返回（原字符串不变）。
    print("s[0:6] =", s[0:6])
    print("s[:6] =", s[:6])
    print("s[6:] =", s[6:])
    print("s[::2] =", s[::2], "（步长为 2）")
    print("s[::-1] =", s[::-1], "（常见技巧：反转）")


def demo_formatting() -> None:
    print("\n=== 2) 格式化 ===")
    name = "Alice"
    score = 93.5

    # 推荐：f-string 可读性最好，性能也很好
    print(f"{name} 的分数是 {score:.1f}")

    # format：适合动态模板、或需要兼容较老代码
    print("{} 的分数是 {:.1f}".format(name, score))

    # %：历史写法，仍会在旧代码中出现
    print("%s 的分数是 %.1f" % (name, score))


def demo_common_methods() -> None:
    print("\n=== 3) 常用方法：清洗与解析 ===")
    raw = "  user=alice; role=admin  \n"
    # [概念] normalization（输入规范化）
    # 定义：在处理外部输入前先 strip/ lower/ 替换等，把“等价但写法不同”的输入统一成一个标准形态。
    # 在此处作用：raw.strip() 去除首尾空白，避免后续 split 解析时出现多余空格导致 key/value 不一致。
    # 关联：
    # - fail fast：规范化之后更容易做校验（例如必须包含 "="），错误更集中。
    # 数据流：raw(str) -> strip 生成新 str cleaned -> 后续解析基于 cleaned 进行。
    cleaned = raw.strip()
    print("strip 后 =", cleaned)

    # 真实场景：解析简单的 key=value;key=value
    # [概念] parsing（解析）
    # 定义：把非结构化字符串按分隔符规则拆分为结构化数据（这里是 dict）。
    # 在此处作用：split(';') 先得到项列表，再对每项 split('=') 得到 key/value，组装成 kv 字典供业务使用。
    # 关联：
    # - maxsplit：限制分割次数，避免 value 中包含 '=' 时被错误拆分。
    # - dict：键值映射结构，后续查找 kv['user'] 平均为 O(1)。
    # 数据流：cleaned -> split(';') 得到 parts(list[str]) -> 循环分解为 key/value -> 写入 kv(dict) -> print 输出。
    parts = [p.strip() for p in cleaned.split(";")]
    kv = {}
    for item in parts:
        key, value = item.split("=", maxsplit=1)
        kv[key.strip()] = value.strip()
    print("解析结果 =", kv)

    # startswith/endswith：比用切片更清晰
    filename = "report_2026.csv"
    print("is csv ?", filename.endswith(".csv"))

    # find vs index：
    # - find 找不到返回 -1（适合“可选匹配”）
    # - index 找不到抛异常（适合“必须存在”）
    text = "hello world"
    print("find('world') =", text.find("world"))
    print("find('xxx') =", text.find("xxx"))


def common_mistakes() -> None:
    print("\n=== 常见错误示例 ===")

    # 1) 试图“修改字符串某个字符”
    s = "abc"
    try:
        s[0] = "A"  # type: ignore[misc]
    except TypeError as exc:
        print("错误：字符串不可变，不能原地修改 ->", exc)

    # [概念] join（高效拼接）
    # 定义：''.join(seq) 会先计算总长度并一次性分配目标字符串，再把片段复制进去；避免循环里不断创建临时字符串。
    # 在此处作用：作为“拼接大量片段”的推荐写法，性能与内存更稳定。
    # 关联：
    # - immutable str：str 不可变导致 '+' 循环拼接容易产生 O(n^2) 拷贝开销。
    # 数据流：words(list[str]) -> join 预估长度 -> 分配结果缓冲区 -> 逐片段拷贝 -> 返回新 str。
    words = ["a", "b", "c"]
    print("''.join(words) =", "".join(words))


def main() -> None:
    demo_index_and_slice()
    demo_formatting()
    demo_common_methods()
    common_mistakes()

    print(
        "\n=== 总结 ===\n"
        "- str 不可变；多次拼接优先用 join。\n"
        "- 切片左闭右开，让长度计算与边界处理更自然。\n"
        "- f-string 是现代 Python 的首选格式化方式。\n"
    )


if __name__ == "__main__":
    main()
