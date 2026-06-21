import uvicorn
from fastapi import FastAPI, Request
from pydantic import BaseModel
from starlette.responses import PlainTextResponse

from rag_qa.core.vector_store import VectorStore
from base import nacos_config, logger, config

app = FastAPI(
    title="Agent Center RAG Server",
    description="智能体中心ARG服务"
)


def system_exception_handler(req: Request, exc: Exception):
    """将未捕获异常转换为 500 响应。"""
    return PlainTextResponse(
        content=str(exc),
        status_code=500
    )


app.add_exception_handler(Exception, system_exception_handler)


def register_service():
    """向 Nacos 注册本服务实例。"""
    client = nacos_config.get_discovery_client()
    ip = nacos_config.get_discovery_ip()
    service_name = nacos_config.get_discovery_name()
    port = int(config.AC_PORT)
    group_name = nacos_config.get_discovery_group()

    result = client.add_naming_instance(
        service_name=service_name,
        ip=ip,
        port=port,
        group_name=group_name,
        heartbeat_interval=10
    )
    logger.info(f"✅ Registered {service_name} to Nacos: {result}")
    return result


def deregister_service():
    """从 Nacos 注销本服务实例。"""
    ip = nacos_config.get_discovery_ip()
    service_name = nacos_config.get_discovery_name()
    port = int(config.AC_PORT)

    result = nacos_config.get_discovery_client().remove_naming_instance(
        service_name, ip, port
    )
    logger.info(f"🧹 Deregistered {service_name} from Nacos")
    return result


async def startup():
    register_service()


async def shutdown():
    deregister_service()


app.add_event_handler("startup", startup)
app.add_event_handler("shutdown", shutdown)

vector_store = VectorStore()


class QueryRequest(BaseModel):
    query_text: str
    k: int = 5
    m: int = 2


@app.post("/query")
def query(req: QueryRequest):
    results = vector_store.hybrid_search_with_rerank(req.query_text, k=req.k, m=req.m, source_filter='tj')
    data = [{"content": result.page_content} for result in results]
    return {"data": data}


def start():
    uvicorn.run(
        app,
        host=config.AC_HOST,
        port=config.AC_PORT,
        log_level="info",
        access_log=False,
    )


if __name__ == "__main__":
    start()
