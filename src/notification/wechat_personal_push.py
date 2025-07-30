#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微信个人推送脚本
支持多种推送方式：Server酱、钉钉、飞书等
"""

import json
import requests
import os
from datetime import datetime

class WeChatPusher:
    """微信推送类"""
    
    def __init__(self, config_file=None):
        if config_file is None:
            import os
            # 从 src/notification/wechat_personal_push.py 回到项目根目录，然后到 config 目录
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            config_dir = os.path.join(project_root, 'config')
            self.config_file = os.path.join(config_dir, 'wechat_personal_config.json')
        else:
            self.config_file = config_file
        self.config = self.load_config()
    
    def load_config(self):
        """加载配置文件"""
        if not os.path.exists(self.config_file):
            self.create_sample_config()
            return {}
        
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"❌ 读取配置文件失败: {e}")
            return {}
    
    def create_sample_config(self):
        """创建示例配置文件"""
        config = {
            "push_method": "serverchan",
            "enabled": False,
            "serverchan": {
                "sendkey": "YOUR_SENDKEY_HERE",
                "description": "Server酱推送，获取sendkey: https://sct.ftqq.com/"
            },
            "dingtalk": {
                "webhook": "https://oapi.dingtalk.com/robot/send?access_token=YOUR_TOKEN",
                "secret": "YOUR_SECRET",
                "description": "钉钉机器人推送"
            },
            "feishu": {
                "webhook": "https://open.feishu.cn/open-apis/bot/v2/hook/YOUR_WEBHOOK",
                "description": "飞书机器人推送"
            },
            "instructions": [
                "1. 选择推送方式，修改 push_method 字段",
                "2. 填写对应的配置信息",
                "3. 将 enabled 改为 true",
                "4. 运行测试: python3 wechat_personal_push.py"
            ]
        }
        
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            print(f"✅ 已创建配置文件: {self.config_file}")
            print("请根据需要选择推送方式并填写配置")
        except Exception as e:
            print(f"❌ 创建配置文件失败: {e}")
    
    def send_via_serverchan(self, title, content):
        """通过Server酱推送"""
        sendkey = self.config.get('serverchan', {}).get('sendkey')
        if not sendkey or sendkey == "YOUR_SENDKEY_HERE":
            print("❌ 请先配置 Server酱 sendkey")
            return False
        
        url = f"https://sctapi.ftqq.com/{sendkey}.send"
        data = {
            "title": title,
            "desp": content
        }
        
        try:
            response = requests.post(url, data=data, timeout=10)
            if response.status_code == 200:
                result = response.json()
                if result.get('code') == 0:
                    print("✅ Server酱推送成功")
                    return True
                else:
                    print(f"❌ Server酱推送失败: {result.get('message')}")
                    return False
            else:
                print(f"❌ HTTP请求失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Server酱推送异常: {e}")
            return False
    
    def send_via_dingtalk(self, title, content):
        """通过钉钉推送"""
        webhook = self.config.get('dingtalk', {}).get('webhook')
        if not webhook or 'YOUR_TOKEN' in webhook:
            print("❌ 请先配置钉钉机器人 webhook")
            return False
        
        message = f"**{title}**\n\n{content}"
        data = {
            "msgtype": "markdown",
            "markdown": {
                "title": title,
                "text": message
            }
        }
        
        try:
            response = requests.post(
                webhook,
                json=data,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('errcode') == 0:
                    print("✅ 钉钉推送成功")
                    return True
                else:
                    print(f"❌ 钉钉推送失败: {result.get('errmsg')}")
                    return False
            else:
                print(f"❌ HTTP请求失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ 钉钉推送异常: {e}")
            return False
    
    def send_via_feishu(self, title, content):
        """通过飞书推送"""
        webhook = self.config.get('feishu', {}).get('webhook')
        if not webhook or 'YOUR_WEBHOOK' in webhook:
            print("❌ 请先配置飞书机器人 webhook")
            return False
        
        message = f"**{title}**\n\n{content}"
        data = {
            "msg_type": "text",
            "content": {
                "text": message
            }
        }
        
        try:
            response = requests.post(
                webhook,
                json=data,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('code') == 0:
                    print("✅ 飞书推送成功")
                    return True
                else:
                    print(f"❌ 飞书推送失败: {result.get('msg')}")
                    return False
            else:
                print(f"❌ HTTP请求失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ 飞书推送异常: {e}")
            return False
    
    def send_message(self, title, content):
        """发送消息"""
        if not self.config.get('enabled', False):
            print("⭕ 推送功能已禁用")
            return True
        
        push_method = self.config.get('push_method', 'serverchan')
        
        if push_method == 'serverchan':
            return self.send_via_serverchan(title, content)
        elif push_method == 'dingtalk':
            return self.send_via_dingtalk(title, content)
        elif push_method == 'feishu':
            return self.send_via_feishu(title, content)
        else:
            print(f"❌ 不支持的推送方式: {push_method}")
            return False

def send_contests_to_wechat():
    """读取比赛信息并发送到微信"""
    
    # 获取消息文件路径
    import os
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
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
    
    # 创建推送器
    pusher = WeChatPusher()
    
    # 发送消息
    title = "🏆 编程竞赛信息推送"
    print(f"📤 正在发送消息...")
    success = pusher.send_message(title, message)
    
    if success:
        # 记录发送日志
        log_data = {
            'send_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'success': True,
            'push_method': pusher.config.get('push_method', 'unknown'),
            'message_length': len(message)
        }
        
        try:
            logs_dir = os.path.join(project_root, 'logs')
            os.makedirs(logs_dir, exist_ok=True)
            log_file = os.path.join(logs_dir, 'wechat_personal_send_log.json')
            with open(log_file, 'w', encoding='utf-8') as f:
                json.dump(log_data, f, ensure_ascii=False, indent=2)
        except:
            pass
    
    return success

def main():
    """主函数"""
    print("🤖 微信个人推送脚本启动")
    
    # 检查是否存在配置文件
    import os
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    config_dir = os.path.join(project_root, 'config')
    config_file = os.path.join(config_dir, 'wechat_personal_config.json')
    
    if not os.path.exists(config_file):
        print("📝 首次运行，创建配置文件...")
        pusher = WeChatPusher()
        print("\n📖 使用说明：")
        print("1. Server酱（推荐）：关注 'Server酱' 微信公众号，获取sendkey")
        print("2. 钉钉机器人：在钉钉群中添加自定义机器人")
        print("3. 飞书机器人：在飞书群中添加自定义机器人")
        return
    
    # 发送消息
    success = send_contests_to_wechat()
    
    if success:
        print("🎉 推送完成！")
    else:
        print("💥 推送失败，请检查配置和网络")

if __name__ == "__main__":
    main()
