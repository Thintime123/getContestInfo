import logging
import os
from datetime import datetime

def setup_logger(name, log_file=None, level=logging.INFO):
    """设置日志记录器"""
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # 避免重复添加处理器
    if logger.handlers:
        return logger
    
    # 创建格式化器
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # 文件处理器
    if log_file:
        # 确保日志目录存在
        log_dir = os.path.dirname(log_file)
        if log_dir:
            os.makedirs(log_dir, exist_ok=True)
        
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger

def get_project_root():
    """获取项目根目录"""
    current_file = os.path.abspath(__file__)
    # 从 src/utils/logger.py 回到项目根目录
    return os.path.dirname(os.path.dirname(os.path.dirname(current_file)))

def get_logs_dir():
    """获取日志目录"""
    return os.path.join(get_project_root(), 'logs')

def get_data_dir():
    """获取数据目录"""
    return os.path.join(get_project_root(), 'data')

def get_config_dir():
    """获取配置目录"""
    return os.path.join(get_project_root(), 'config')
