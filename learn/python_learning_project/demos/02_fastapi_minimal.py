"""
文件名: 02_fastapi_minimal.py
主题: Web 开发入门示例（FastAPI 最小可运行）

学习目标:
1. 理解 ASGI 应用与路由的最小形态
2. 学会用 uvicorn 启动服务
3. 体验 FastAPI 的自动文档（Swagger UI）

核心概念:
- FastAPI 应用对象
- 路由与依赖注入（本例仅用最小路由）
- 自动文档：/docs

运行方式（项目根目录）:
  pip install -r requirements.txt
  uvicorn python_learning_project.demos.02_fastapi_minimal:app --reload
然后访问：
  http://127.0.0.1:8000/
  http://127.0.0.1:8000/docs
"""

from __future__ import annotations


try:
    from fastapi import FastAPI
except ModuleNotFoundError as exc:
    print("缺少依赖：fastapi/uvicorn。请先安装：pip install -r requirements.txt")
    raise SystemExit(1) from exc


app = FastAPI()


@app.get("/")
def home() -> dict[str, str]:
    # [概念] ASGI app & route（ASGI 应用与路由）
    # 定义：FastAPI 基于 ASGI 协议；装饰器 @app.get 声明一个 GET 路由，函数签名决定请求参数与响应模型。
    # 在此处作用：定义根路径返回 JSON；FastAPI 根据返回值自动序列化为 JSON 并设置响应头。
    # 数据流：客户端请求 / -> 路由匹配到 home -> 执行视图函数 -> 返回 dict -> 框架序列化为 JSON 响应。
    return {"msg": "Hello from FastAPI"}


@app.get("/echo")
def echo(msg: str = "default") -> dict[str, str]:
    # [概念] dependency-injected params（依赖注入式参数解析）
    # 定义：FastAPI 根据函数参数名与类型注解从查询参数/路径体/表单中解析值；默认值提供缺省行为。
    # 在此处作用：从查询参数 ?msg=... 解析字符串；未提供时使用 "default"。
    # 数据流：请求 /echo?msg=hi -> 框架解析 msg="hi" -> 调用 echo -> 返回 {"msg":"hi"} -> JSON 响应。
    return {"msg": msg}
