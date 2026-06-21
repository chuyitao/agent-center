# -*- coding: utf-8 -*-
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse
import json
import uuid
from new_main import IntegratedQASystem
from base import config

app = FastAPI(title="集成问答系统 API", description="基于 RAG + MySQL + Redis 的问答系统 FastAPI 接口")

qa_system = IntegratedQASystem()


@app.post("/query")
async def handle_query(request: Request):
    """
    接收 JSON 查询请求，以 SSE 流式返回答案。

    请求体字段：query、source_filter（可选）、session_id（可选）。
  """

    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="无效的 JSON 数据")

    query = body.get("query", "").strip()
    source_filter = body.get("source_filter", None)
    session_id = body.get("session_id", None)

    if not query:
        raise HTTPException(status_code=400, detail="查询内容不能为空")

    if not session_id:
        session_id = str(uuid.uuid4())

    valid_sources = config.VALID_SOURCES
    if source_filter and source_filter not in valid_sources:
        raise HTTPException(
            status_code=400,
            detail=f"无效的学科类别。支持: {valid_sources}"
        )

    def generate_response():
        try:
            for token, is_complete in qa_system.query(
                query=query,
                source_filter=source_filter,
                session_id=session_id
            ):
                message = {
                    "token": token,
                    "is_complete": is_complete,
                    "session_id": session_id
                }
                yield f"data: {json.dumps(message, ensure_ascii=False)}\n\n"

        except Exception as e:
            error_msg = f"处理查询时发生错误: {str(e)}"
            qa_system.logger.error(error_msg)
            message = {
                "error": error_msg,
                "is_complete": True
            }
            yield f"data: {json.dumps(message, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        generate_response(),
        media_type="text/event-stream"
    )


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
