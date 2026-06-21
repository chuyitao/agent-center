# -*- coding:utf-8 -*-
from mysql_qa import MySQLClient, RedisClient, BM25Search
from rag_qa import VectorStore, RAGSystem
from base import logger, config
from openai import OpenAI
import time


class IntegratedQASystem:
    def __init__(self):
        self.logger = logger
        self.mysql_client = MySQLClient()
        self.redis_client = RedisClient()
        self.bm25_search = BM25Search(self.redis_client, self.mysql_client)
        try:
            self.client = OpenAI(api_key=config.DASHSCOPE_API_KEY, base_url=config.DASHSCOPE_BASE_URL)
        except Exception as e:
            self.logger.error(f"OpenAI 客户端初始化失败: {e}")
            raise
        self.vector_store = VectorStore()
        self.rag_system = RAGSystem(self.vector_store, self.call_dashscope)

    def call_dashscope(self, prompt):
        try:
            completion = self.client.chat.completions.create(
                model=self.config.LLM_MODEL,
                messages=[
                    {"role": "system", "content": "你是一个有用的助手。"},
                    {"role": "user", "content": prompt},
                ]
            )
            return completion.choices[0].message.content if completion.choices else "错误：无效的 LLM 响应"
        except Exception as e:
            self.logger.error(f"LLM 调用失败: {e}")
            return f"错误：LLM 调用失败 - {e}"

    def query(self, query, source_filter=None):
        start_time = time.time()
        self.logger.info(f"处理查询: '{query}'")
        answer, need_rag = self.bm25_search.search(query, threshold=0.85)
        if answer:
            self.logger.info(f"MySQL 答案: {answer}")
            processing_time = time.time() - start_time
            self.logger.info(f"查询处理耗时 {processing_time:.2f}秒")
            return answer
        elif need_rag:
            self.logger.info("无可靠 MySQL 答案，回退到 RAG")
            answer = self.rag_system.generate_answer(query, source_filter=source_filter)
            self.logger.info(f"RAG 答案: {answer}")
            processing_time = time.time() - start_time
            self.logger.info(f"查询处理耗时 {processing_time:.2f}秒")
            return answer
        else:
            self.logger.info("未找到答案")
            processing_time = time.time() - start_time
            self.logger.info(f"查询处理耗时 {processing_time:.2f}秒")
            return "未找到答案"


def main():
    qa_system = IntegratedQASystem()
    try:
        print("\n欢迎使用集成问答系统！")
        print(f"支持的来源: {config.VALID_SOURCES}")
        print("输入查询进行问答，输入 'exit' 退出。")
        while True:
            query = input("\n输入查询: ").strip()
            if query.lower() == "exit":
                logger.info("退出系统")
                print("再见！")
                break
            source_filter = input(f"输入来源过滤 ({'/'.join(config.VALID_SOURCES)}) (按 Enter 跳过): ").strip()
            if source_filter and source_filter not in config.VALID_SOURCES:
                logger.warning(f"无效来源 '{source_filter}'，忽略过滤")
                print(f"无效来源 '{source_filter}'，继续无过滤。")
                source_filter = None
            answer = qa_system.query(query, source_filter)
            print(f"\n答案: {answer}")
    except Exception as e:
        logger.error(f"系统错误: {e}")
        print(f"发生错误: {e}")
    finally:
        qa_system.mysql_client.close()


if __name__ == '__main__':
    main()
