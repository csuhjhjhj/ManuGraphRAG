# -*- coding: utf-8 -*-
"""
配置文件
"""

import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """基础配置"""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'process-recommendation-system-secret-key')
    
    # Qwen API配置
    DASHSCOPE_API_KEY = os.environ.get('DASHSCOPE_API_KEY', '')
    QWEN_MODEL = os.environ.get('QWEN_MODEL', 'qwen-turbo')
    
    # 数据文件路径
    DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
    KNOWLEDGE_FILE = os.path.join(DATA_DIR, 'knowledge.json')
    USERS_FILE = os.path.join(DATA_DIR, 'users.json')


class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True


class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
