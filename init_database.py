import pymysql
from dotenv import load_dotenv
import os

load_dotenv()

DB_CONFIG = {
    'host': os.getenv('DATABASE_HOST'),
    'port': int(os.getenv('DATABASE_PORT')),
    'user': os.getenv('DATABASE_USER'),
    'password': os.getenv('DATABASE_PASSWORD')
}

DATABASE_NAME = os.getenv('DATABASE_NAME')


def create_database():
    try:
        conn = pymysql.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{DATABASE_NAME}` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print(f"数据库 '{DATABASE_NAME}' 创建成功！")
        
        cursor.close()
        conn.close()
        return True
    except Exception as e:
        print(f"创建数据库失败：{e}")
        return False


if __name__ == "__main__":
    print("开始创建数据库...")
    if create_database():
        print("接下来运行 models.py 创建表结构")
        import models
        models.init_db()
    else:
        print("请先检查 MySQL 配置和环境变量")
