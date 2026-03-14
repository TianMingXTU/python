"""
文件名: 01_flask_minimal.py
主题: Web 开发入门示例（Flask 最小可运行）

学习目标:
1. 理解 Web 服务最小形态：路由 -> 处理请求 -> 返回响应
2. 学会启动 Flask 开发服务器
3. 认识生产部署与开发模式的差异（这里只做入门演示）

核心概念:
- 路由（route）：URL -> 处理函数
- 请求/响应：HTTP 的基本交互模型

使用场景:
- 小型工具服务、内部接口、原型验证

运行方式（项目根目录）:
  pip install -r requirements.txt
  python -m python_learning_project.demos.01_flask_minimal
然后访问：
  http://127.0.0.1:5000/
"""

from __future__ import annotations


def main() -> None:
    try:
        from flask import Flask, jsonify, request
    except ModuleNotFoundError as exc:
        print("缺少依赖：Flask。请先安装：pip install -r requirements.txt")
        raise SystemExit(1) from exc

    app = Flask(__name__)

    @app.get("/")
    def home():  # type: ignore[no-untyped-def]
        # [概念] route（路由）与 WSGI app
        # 定义：Flask 基于 WSGI；@app.get 注册 GET 路由，视图函数返回字符串/字典/Response 作为响应。
        # 在此处作用：根路径直接返回纯文本响应。
        # 数据流：客户端请求 / -> 路由匹配 home -> 函数返回字符串 -> Flask 构造 HTTP 响应返回。
        return "Hello from Flask!"

    @app.get("/echo")
    def echo():  # type: ignore[no-untyped-def]
        # [概念] request args（查询参数）
        # 定义：request.args 是查询参数字典（不可变字典 MultiDict）；可提供默认值。
        # 数据流：请求 /echo?msg=hi -> 解析 msg -> jsonify 序列化为 JSON -> 返回给客户端。
        msg = request.args.get("msg", "default")
        return jsonify({"msg": msg})

    app.run(host="127.0.0.1", port=5000, debug=True)
    # [概念] dev server（开发服务器）
    # 定义：Flask 自带的开发服务器仅用于开发调试；生产应使用 gunicorn/uwsgi 等 + 反向代理。
    # 在此处作用：快速启动本地服务，便于体验路由与响应。


if __name__ == "__main__":
    main()
