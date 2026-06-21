# -*- coding:utf-8 -*-
import configparser
import os

current_file_path = os.path.abspath(__file__)
current_dir_path = os.path.dirname(current_file_path)
project_root = os.path.dirname(current_dir_path)

config_file_path = os.path.join(project_root, 'config.ini')


class Config():
    def __init__(self, config_file=config_file_path):
        self.config = configparser.ConfigParser()
        with open(config_file, encoding='utf-8') as f:
            self.config.read_file(f)

        self.MYSQL_HOST = self.config.get('mysql', 'host', fallback='localhost')
        self.MYSQL_USER = self.config.get('mysql', 'user', fallback='root')
        self.MYSQL_PASSWORD = self.config.get('mysql', 'password', fallback='123456')
        self.MYSQL_DATABASE = self.config.get('mysql', 'database', fallback='subjects_kg')

        self.REDIS_HOST = self.config.get('redis', 'host', fallback='localhost')
        self.REDIS_PORT = self.config.getint('redis', 'port', fallback=6379)
        self.REDIS_PASSWORD = self.config.get('redis', 'password', fallback='1234')
        self.REDIS_DB = self.config.getint('redis', 'db', fallback=0)

        self.MILVUS_HOST = self.config.get('milvus', 'host', fallback='localhost')
        self.MILVUS_PORT = self.config.get('milvus', 'port', fallback='19530')
        self.MILVUS_DATABASE_NAME = self.config.get('milvus', 'database_name', fallback='itcast')
        self.MILVUS_COLLECTION_NAME = self.config.get('milvus', 'collection_name', fallback='edurag_final')

        self.LLM_MODEL = self.config.get('llm', 'model', fallback='qwen-plus')
        api_key = self.config.get('llm', 'dashscope_api_key')
        if api_key.startswith("${") and api_key.endswith("}"):
            api_key = os.getenv(api_key[2:-1], "")
        self.DASHSCOPE_API_KEY = api_key
        self.DASHSCOPE_BASE_URL = self.config.get('llm', 'dashscope_base_url',
                                                  fallback='https://dashscope.aliyuncs.com/compatible-mode/v1')

        self.PARENT_CHUNK_SIZE = self.config.getint('retrieval', 'parent_chunk_size', fallback=1200)
        self.CHILD_CHUNK_SIZE = self.config.getint('retrieval', 'child_chunk_size', fallback=300)
        self.CHUNK_OVERLAP = self.config.getint('retrieval', 'chunk_overlap', fallback=50)
        self.RETRIEVAL_K = self.config.getint('retrieval', 'retrieval_k', fallback=5)
        self.CANDIDATE_M = self.config.getint('retrieval', 'candidate_m', fallback=2)

        self.CUSTOMER_SERVICE_PHONE = self.config.get('app', 'customer_service_phone')
        self.VALID_SOURCES = eval(self.config.get('app', 'valid_sources', fallback=["ai", "java", "test", "ops", "bigdata"]))
        self.LOG_FILE = self.config.get('logger', 'log_file', fallback='logs/app.log')

        self.AC_PORT = self.config.getint('ac', 'port', fallback=18077)
        self.AC_HOST = self.config.get('ac', 'host', fallback="0.0.0.0")

        self.NACOS_SERVER_ADDR = self.config.get('nacos', 'server-addr', fallback='127.0.0.1:8848')
        self.NACOS_USERNAME = self.config.get('nacos', 'username', fallback='nacos')
        self.NACOS_PASSWORD = self.config.get('nacos', 'password', fallback='nacos')
        self.NACOS_DISCOVERY_NAME = self.config.get('nacos', 'discovery_name', fallback='nacos')
        self.NACOS_DISCOVERY_NAMESPACE = self.config.get('nacos', 'discovery_namespace', fallback='public')
        self.NACOS_DISCOVERY_GROUP = self.config.get('nacos', 'discovery_group', fallback='DEFAULT_GROUP')
        self.NACOS_DISCOVERY_IP = self.config.get('nacos', 'discovery_ip', fallback='127.0.0.1')


config = Config()

if __name__ == '__main__':
    conf = Config()
    print(conf.CHUNK_OVERLAP)
    print(conf.VALID_SOURCES)
    print(type(conf.VALID_SOURCES))
