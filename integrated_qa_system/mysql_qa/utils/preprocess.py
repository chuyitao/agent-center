import jieba
import os, sys

current_dir = os.path.dirname(os.path.abspath(__file__))
module_dir = os.path.dirname(current_dir)
project_root = os.path.dirname(module_dir)
sys.path.insert(0, project_root)
from base import logger


def preprocess_text(text):
    logger.info("开始预处理文本")
    try:
        return jieba.lcut(text.lower())
    except AttributeError as e:
        logger.error(f"文本预处理失败: {e}")
        return []


if __name__ == '__main__':
    print(preprocess_text(text="黑马程序员"))
