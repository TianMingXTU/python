"""
文件名: 09_trie.py
主题: Trie（前缀树，用空间换时间的字符串索引结构）

本文件实现一个教学版 Trie：
- 查询/插入的代价与字符串长度 L 相关（近似 O(L)），而不是与词典规模直接相关
- 前缀查询与自动补全是 Trie 的典型优势，但代价是节点与 children 的内存占用

注释约定：关键概念在对应代码行后紧跟解释，包含 定义/作用/关联/数据流 四部分。
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class TrieNode:
    children: dict[str, "TrieNode"] = field(default_factory=dict)
    is_word: bool = False


class Trie:
    def __init__(self) -> None:
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        node = self.root
        for ch in word:
            node = node.children.setdefault(ch, TrieNode())
        node.is_word = True
        # 概念：Prefix Path（前缀路径）与节点创建
        # 定义：Trie 把字符串按字符逐层展开；每个字符是一条边，整条路径表示一个前缀。
        # 作用：setdefault 在不存在该字符分支时创建子节点，使插入能在一次扫描中完成。
        # 关联：这也是 Trie 空间大的根源：每个不同前缀都需要节点/children 容器；工程上常用 Radix Tree 压缩连续单分支路径。
        # 数据流：word -> 从 root 开始逐字符 ch -> children.setdefault(ch) 获取/创建子节点 -> 移动 node -> 扫描结束后设置 is_word=True 标记完整单词。

    def contains(self, word: str) -> bool:
        node = self.root
        for ch in word:
            node = node.children.get(ch)
            if node is None:
                return False
        return node.is_word
        # 概念：O(L) Lookup（按长度查找）
        # 定义：contains 的代价主要取决于字符串长度 L：每个字符一次 dict 查找；与词典规模 n 的关系较弱。
        # 作用：逐字符沿 children 路径向下走，任何一层缺失就可立即失败返回 False。
        # 关联：与 hash table 的 O(1) 不同，Trie 在前缀查询上更自然；但单次查找会做多次 dict 查找，常数因子不一定更小。
        # 数据流：node=root -> 对每个 ch 做 children.get(ch) -> 若缺失返回 False -> 扫描完后检查 is_word 决定是否“完整命中”。

    def starts_with(self, prefix: str) -> bool:
        node = self.root
        for ch in prefix:
            node = node.children.get(ch)
            if node is None:
                return False
        return True

    def autocomplete(self, prefix: str, limit: int = 10) -> list[str]:
        node = self.root
        for ch in prefix:
            node = node.children.get(ch)
            if node is None:
                return []

        out: list[str] = []

        def dfs(cur: TrieNode, path: list[str]) -> None:
            if len(out) >= limit:
                return
            if cur.is_word:
                out.append(prefix + "".join(path))
            for ch2, nxt in cur.children.items():
                path.append(ch2)
                dfs(nxt, path)
                path.pop()

        dfs(node, [])
        return out
        # 概念：DFS + Backtracking（深度优先与回溯收集）
        # 定义：回溯是在 DFS 中“选择->递归->撤销选择”的模式，用于枚举所有可行后缀。
        # 作用：从 prefix 对应的节点开始 DFS，遇到 is_word 就把 prefix+path 作为一个候选词加入 out，并用 limit 控制输出规模。
        # 关联：这与敏感词匹配/路由匹配类似：先定位到某条前缀路径，再在子树里枚举/匹配；工程上需要考虑大子树导致的爆炸与超时。
        # 数据流：prefix -> 沿 Trie 走到 node -> dfs(node,[]) -> path 记录当前后缀字符 -> 命中单词则拼接输出 -> 递归遍历 children -> pop 回退。


def demo_trie() -> None:
    print("\n=== Trie 可运行示例：前缀查询与自动补全 ===")
    words = ["app", "apple", "apply", "ape", "api", "banana", "band", "bandit"]
    trie = Trie()
    for w in words:
        trie.insert(w)

    for q in ["app", "ap", "ban", "bad"]:
        print(f"starts_with({q!r}) ->", trie.starts_with(q))

    for q in ["app", "appl", "band", "banan"]:
        print(f"contains({q!r}) ->", trie.contains(q))

    print("autocomplete('ap') ->", trie.autocomplete("ap"))
    print("autocomplete('ban') ->", trie.autocomplete("ban"))

    print("架构联想：路由匹配（/api/v1/...）也可视为对路径片段做 Trie 匹配。")


def common_mistakes() -> None:
    print("\n=== 常见误区提醒 ===")
    print("1) 认为 Trie 一定更快：当 key 很短/数据量不大时，哈希表可能更简单也足够快。")
    print("2) 忽略内存：节点很多、children dict 很重，生产实现需要压缩与共享。")
    print("3) 忘了字符集规模：字符集越大，children 结构越难优化。")


def architect_summary() -> None:
    print("\n=== 架构视角总结 ===")
    print("- Trie 的价值在于把“规模”从查询代价中剥离，让查询更依赖 key 长度。")
    print("- 但代价是内存与实现复杂度：工程里常见 Radix Tree / Double-Array Trie 等优化。")
    print("- 面试常问：Trie 与哈希表在前缀查询上的差异？Trie 的空间为什么大？怎么压缩？")


def main() -> None:
    demo_trie()
    common_mistakes()
    architect_summary()


if __name__ == "__main__":
    main()
