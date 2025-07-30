import json
import os

def get_project_root():
    """获取项目根目录"""
    # 从 src/utils/config.py 回到项目根目录
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def get_config_dir():
    """获取配置目录"""
    return os.path.join(get_project_root(), 'config')

def load_config(config_name):
    """加载配置文件"""
    config_path = os.path.join(get_config_dir(), config_name)
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"配置文件 {config_path} 不存在")
        return {}
    except json.JSONDecodeError:
        print(f"配置文件 {config_path} 格式错误")
        return {}

def save_config(config_name, config_data):
    """保存配置文件"""
    config_dir = get_config_dir()
    os.makedirs(config_dir, exist_ok=True)
    
    config_path = os.path.join(config_dir, config_name)
    try:
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config_data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"保存配置文件失败: {e}")
        return False
