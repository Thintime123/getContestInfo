#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微信群自动推送脚本示例
支持企业微信机器人webhook推送
"""

import json
import requests
import os
from datetime import datetime

def send_to_wechat_bot(webhook_url, message):
    """
    发送消息到企业微信群机器人
    
    Args:
        webhook_url: 企业微信机器人的webhook地址
        message: 要发送的消息内容
    
    Returns:
        bool: 发送是否成功
    """
    try:
        # 企业微信机器人消息格式
        data = {
            "msgtype": "text",
            "text": {
                "content": message
            }
        }
        
        response = requests.post(
            webhook_url,
            json=data,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('errcode') == 0:
                print("✅ 消息发送成功")
                return True
            else:
                print(f"❌ 发送失败: {result.get('errmsg', '未知错误')}")
                return False
        else:
            print(f"❌ HTTP请求失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 发送异常: {e}")
        return False

def send_contests_to_wechat():
    """读取比赛信息并发送到微信群"""
    
    # 获取配置文件路径
    import os
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    config_dir = os.path.join(project_root, 'config')
    config_file = os.path.join(config_dir, 'wechat_config.json')
    
    if not os.path.exists(config_file):
        print(f"❌ 配置文件 {config_file} 不存在")
        print("请创建配置文件，格式如下：")
        print("""
{
  "webhook_url": "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=YOUR_KEY_HERE",
  "enabled": true
}
        """)
        return False
    
    # 读取配置
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
    except Exception as e:
        print(f"❌ 读取配置文件失败: {e}")
        return False
    
    if not config.get('enabled', False):
        print("⭕ 微信推送功能已禁用")
        return True
    
    webhook_url = config.get('webhook_url')
    if not webhook_url:
        print("❌ 配置文件中缺少 webhook_url")
        return False
    
    # 检查消息文件
    data_dir = os.path.join(project_root, 'data')
    message_file = os.path.join(data_dir, 'wechat_message.txt')
    if not os.path.exists(message_file):
        print(f"❌ 消息文件 {message_file} 不存在，请先运行 main.py")
        return False
    
    # 读取消息内容
    try:
        with open(message_file, 'r', encoding='utf-8') as f:
            message = f.read().strip()
    except Exception as e:
        print(f"❌ 读取消息文件失败: {e}")
        return False
    
    if not message:
        print("⭕ 消息内容为空")
        return True
    
    # 发送消息
    print(f"📤 正在发送消息到微信群...")
    success = send_to_wechat_bot(webhook_url, message)
    
    if success:
        # 记录发送日志
        log_data = {
            'send_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'success': True,
            'message_length': len(message)
        }
        
        try:
            # 获取正确的日志文件路径
            import os
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            logs_dir = os.path.join(project_root, 'logs')
            os.makedirs(logs_dir, exist_ok=True)
            log_file = os.path.join(logs_dir, 'wechat_send_log.json')
            
            with open(log_file, 'w', encoding='utf-8') as f:
                json.dump(log_data, f, ensure_ascii=False, indent=2)
        except:
            pass
    
    return success

def create_sample_config():
    """创建示例配置文件"""
    # 获取正确的配置文件路径
    import os
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    config_dir = os.path.join(project_root, 'config')
    config_file = os.path.join(config_dir, 'wechat_config.json')
    
    config = {
        "webhook_url": "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=YOUR_KEY_HERE",
        "enabled": False,
        "description": "将 enabled 设为 true 并填入正确的 webhook_url 后即可使用"
    }
    
    try:
        # 确保 config 目录存在
        os.makedirs(config_dir, exist_ok=True)
        
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        print(f"✅ 已创建示例配置文件: {config_file}")
        print("请编辑该文件并填入正确的 webhook_url")
        return True
    except Exception as e:
        print(f"❌ 创建配置文件失败: {e}")
        return False

def main():
    """主函数"""
    print("🤖 微信群推送脚本启动")
    
    # 获取正确的配置文件路径
    import os
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    config_dir = os.path.join(project_root, 'config')
    config_file = os.path.join(config_dir, 'wechat_config.json')
    
    # 检查是否存在配置文件
    if not os.path.exists(config_file):
        print("📝 首次运行，创建配置文件...")
        create_sample_config()
        return
    
    # 发送消息
    success = send_contests_to_wechat()
    
    if success:
        print("🎉 推送完成！")
    else:
        print("💥 推送失败，请检查配置和网络")

if __name__ == "__main__":
    main()
