# 小型 AI 应用后端（FastAPI）

该项目实现了一个使用 FastAPI 的后端服务，提供以下功能：
- 获取所有功能列表
- 同步调用具体功能（中译英、英译中、总结）
- 异步任务 + 轮询结果（任务提交、查询结果、流式订阅）
- 流式返回（SSE）支持前端边发边收

说明：已接入 OpenAI 官方 Python SDK（`openai`），通过环境变量读取 API Key；你可将模型名等参数改为自己的配置。

## 启动方式

1. 安装依赖
```
pip install -r requirements.txt
```

2. 配置环境变量（不在代码中硬编码）
```
export OPENAI_API_KEY="<你的 OpenAI Key>"
# 可选：指定模型，默认 gpt-4o-mini
export OPENAI_MODEL="gpt-4o-mini"
```

3. 启动开发服务（Swagger 在 `/docs`）
```
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

4. 访问接口与文档
- 健康检查: `GET http://localhost:8000/health`
- Swagger: `http://localhost:8000/docs`

## 接口说明

- `GET /features`
  - 返回支持的功能列表（`translate_zh_en`、`translate_en_zh`、`summarize`）

- `POST /run`
  - 请求体：
    ```json
    {
      "feature": "translate_zh_en | translate_en_zh | summarize",
      "input_text": "string",
      "stream": false
    }
    ```
  - 返回：
    - `stream=false`：同步 JSON 结果
    - `stream=true`：流式 SSE（`text/event-stream`），前端可边收边显示

- 异步任务：
  - `POST /tasks` 提交任务，返回 `job_id`
  - `GET /tasks/{job_id}` 轮询任务状态与结果
  - `GET /tasks/{job_id}/stream` 以 SSE 订阅任务的流式分片

## 代码结构

```
app/
  __init__.py
  main.py          # FastAPI 入口与路由
  llm_client.py    # OpenAI 调用层（同步 + 流式）
  store.py         # 简易内存任务存储（线程安全）
  models.py        # Pydantic 请求/响应模型
requirements.txt
README.md
```

## 替换或自定义大模型

- 当前默认模型为 `gpt-4o-mini`，可通过环境变量 `OPENAI_MODEL` 调整。
- 如需改用 Responses API 或其他模型，替换 `app/llm_client.py` 中的调用方式即可。


