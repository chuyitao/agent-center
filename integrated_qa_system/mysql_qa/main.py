# -*-coding:utf-8-*-
from mysql_qa.db.mysql_client import MySQLClient
from mysql_qa.cache.redis_client import RedisClient
from mysql_qa.retrieval.bm25_search import BM25Search
from base import logger
import time


class MySQLQASystem:
    def __init__(self):
        self.logger = logger
        self.mysql_client = MySQLClient()
        self.redis_client = RedisClient()
        self.bm25_search = BM25Search(self.redis_client, self.mysql_client)

    def query(self, query):
        start_time = time.time()
        self.logger.info(f'处理查询：{query}')
        answer,  _ = self.bm25_search.search(query, threshold=0.85)
        if answer:
            self.logger.info(f'Mysql答案：{answer}')
        else:
            self.logger.info('SQL中未找到答案，需要调用RAG系统')
            answer = 'SQL中未找到答案'
        process_time = time.time() - start_time
        self.logger.info(f'查询处理的耗时：{process_time:.2f}秒')
        return answer


def main():
    mysql_qa = MySQLQASystem()
    try:
        print('\n欢迎使用 MYSQL 问答系统')
        print("输入查询进行回答，输入 'exit' 退出。")
        while True:
            query = input("\n请输入查询：").strip()
            if query.lower() == 'exit':
                logger.info("退出Mysql系统")
                print("再见")
                break
            answer = mysql_qa.query(query)
            print(f'\n答案：{answer}')
    except Exception as e:
        logger.error(f'系统错误：{e}')
    finally:
        mysql_qa.mysql_client.close()


if __name__ == '__main__':
    main()
