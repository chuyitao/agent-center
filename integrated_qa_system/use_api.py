# -*- coding: utf-8 -*-
import requests
import json
import uuid

API_URL = "http://localhost:8000/query"


def stream_query(query: str, source_filter: str = None, session_id: str = None):
    """
    向问答 API 发送流式查询并实时打印 SSE 响应。
    """

    if not session_id:
        session_id = str(uuid.uuid4())
        print(f"生成的会话ID: {session_id}")

    data = {
        "query": query,
        "source_filter": source_filter,
        "session_id": session_id
    }

    print(f"发送查询: {query}")
    if source_filter:
        print(f"学科过滤: {source_filter}")
    print("答案: ", end="", flush=True)

    try:
        with requests.post(API_URL, json=data, stream=True) as response:
            if response.status_code != 200:
                print(f"\n请求失败: {response.status_code} - {response.text}")
                return

            full_answer = ""

            for line in response.iter_lines(decode_unicode=True):
                line = line.strip()
                if not line:
                    continue
                if line.startswith("data:"):
                    try:
                        json_str = line[5:].strip()
                        if not json_str:
                            continue

                        data = json.loads(json_str)

                        if "error" in data:
                            print(f"\n 错误: {data['error']}")
                            return

                        token = data.get("token", "")
                        is_complete = data.get("is_complete", False)

                        print(token, end="", flush=True)
                        full_answer += token

                        if is_complete:
                            print(f"\n 回答完成（总长度: {len(full_answer)} 字符）")
                            print(f"会话ID: {data.get('session_id', session_id)}")
                            break

                    except json.JSONDecodeError as e:
                        print(f"\n JSON 解析失败: {line}")
                        continue

    except requests.exceptions.ConnectionError:
        print(f"\n 连接失败，请确认 FastAPI 服务已运行在 {API_URL}")

    except Exception as e:
        print(f"\n 发生异常: {e}")


if __name__ == "__main__":
    print("开始测试 FastAPI 问答接口\n")
    stream_query("AI学科的课程内容有什么", source_filter="ai")
