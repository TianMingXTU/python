"""
文件名: 05_web_scraping_basic.py
主题: 爬虫基础入门（requests + BeautifulSoup）

学习目标:
1. 学会发起 HTTP 请求并处理异常
2. 学会用 BeautifulSoup 解析 HTML 并提取信息
3. 认识爬虫的工程与法律边界：限速、robots、合规

核心概念:
- requests：最常用的同步 HTTP 客户端
- BeautifulSoup：HTML 解析与选择
- 可靠性：超时、重试、失败处理

使用场景:
- 抓取公开页面信息做汇总（务必遵守网站条款与法律）
"""

from __future__ import annotations


def main() -> None:
    try:
        import requests
        from bs4 import BeautifulSoup
    except ModuleNotFoundError as exc:
        print("缺少依赖：requests/beautifulsoup4。请先安装：pip install -r requirements.txt")
        raise SystemExit(1) from exc

    url = "https://example.com/"
    print("fetch:", url)

    try:
        # [概念] HTTP client with timeout（超时的 HTTP 客户端）
        # 定义：为网络请求设置 timeout，避免网络异常时无限挂起；requests 的 timeout 同时作用于连接与读取。
        # 在此处作用：对 example.com 发起 GET 请求，5s 超时。
        resp = requests.get(url, timeout=5)
        # [概念] raise_for_status（状态码检查）
        # 定义：遇到 4xx/5xx 状态码抛出 HTTPError，便于统一错误处理。
        # 在此处作用：快速失败进入异常分支。
        resp.raise_for_status()
    except requests.RequestException as exc:  # type: ignore[attr-defined]
        print("网络请求失败：", exc)
        raise SystemExit(1) from exc

    # [概念] HTML parsing（HTML 解析）
    # 定义：使用 BeautifulSoup 将 HTML 文本解析为节点树，提供 find/select 等查询接口。
    # 在此处作用：构造 soup 对象并查找首个 <h1> 标签。
    soup = BeautifulSoup(resp.text, "html.parser")
    # [概念] DOM query（节点查询）
    # 定义：find 根据标签名/属性查找节点；get_text 提取纯文本。
    title = soup.find("h1")
    print("h1 =", title.get_text(strip=True) if title else None)

    print(
        "\n=== 常见坑提醒 ===\n"
        "- 加 timeout：避免无限等待。\n"
        "- 做限速与重试：别压垮对方服务。\n"
        "- 尊重 robots.txt 与网站条款，敏感数据要合规。\n"
    )

    print(
        "\n=== 总结 ===\n"
        "- requests 负责下载，BeautifulSoup 负责解析。\n"
        "- 生产爬虫要考虑重试、限速、代理、持久化、断点续爬等工程问题。\n"
    )


if __name__ == "__main__":
    main()
