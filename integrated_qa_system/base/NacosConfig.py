from nacos import NacosClient
from base import config


class NacosConfig:
    """Nacos 服务发现客户端封装。"""

    def __init__(self):
        self.__discovery_client = NacosClient(
            server_addresses="http://" + config.NACOS_SERVER_ADDR,
            namespace=config.NACOS_DISCOVERY_NAMESPACE,
            username=config.NACOS_USERNAME,
            password=config.NACOS_PASSWORD,
            logDir="logs/",
        )
        self.__discovery_client.no_snapshot = True

    def get_discovery_client(self):
        """返回 Nacos 注册中心客户端。"""
        return self.__discovery_client

    def get_discovery_ip(self):
        return config.NACOS_DISCOVERY_IP

    def get_discovery_name(self):
        return config.NACOS_DISCOVERY_NAME

    def get_discovery_group(self):
        return config.NACOS_DISCOVERY_GROUP


nacos_config = NacosConfig()
