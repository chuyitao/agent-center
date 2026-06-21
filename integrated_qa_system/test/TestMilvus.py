from pymilvus import MilvusClient


def operate_db():
    client = MilvusClient(uri="http://192.168.150.101:19530")
    databases = client.list_databases()
    print(f"databases--->{databases}")
    if "itcast" not in databases:
        client.create_database(db_name="itcast")
    else:
        client.using_database(db_name="itcast")
    return client


operate_db()
