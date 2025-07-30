#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能推送脚本
根据配置文件决定推送到哪些平台
"""

import json
import os
import sys
import subprocess
from pathlib import Path

def get_project_root():
    """获取项目根目录"""
    # 从 src/notification/smart_push.py 回到项目根目录
    return Path(__file__).parent.parent.parent

def load_push_config():
    """加载推送配置"""
    config_file = get_project_root() / 'config' / 'push_config.json'
    
    if not config_file.exists():
        print(f"⚠️  推送配置文件不存在: {config_file}")
        print("使用默认配置：仅个人微信推送")
        return {
            "push_settings": {
                "personal_wechat": {"enabled": True},
                "enterprise_wechat": {"enabled": False}
            }
        }
    
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ 读取推送配置失败: {e}")
        print("使用默认配置：仅个人微信推送")
        return {
            "push_settings": {
                "personal_wechat": {"enabled": True},
                "enterprise_wechat": {"enabled": False}
            }
        }

def run_push_script(script_path, script_name):
    """运行推送脚本"""
    try:
        result = subprocess.run(
            [sys.executable, script_path],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        if result.returncode == 0:
            print(f"✅ {script_name}推送成功")
            if result.stdout:
                print(f"输出: {result.stdout.strip()}")
            return True
        else:
            print(f"❌ {script_name}推送失败")
            if result.stderr:
                print(f"错误: {result.stderr.strip()}")
            return False
            
    except subprocess.TimeoutExpired:
        print(f"⏰ {script_name}推送超时")
        return False
    except Exception as e:
        print(f"💥 {script_name}推送异常: {e}")
        return False

def main():
    """主函数"""
    print("🚀 智能推送系统启动")
    
    # 加载推送配置
    config = load_push_config()
    push_settings = config.get('push_settings', {})
    
    # 获取脚本路径
    project_root = get_project_root()
    personal_script = project_root / 'src' / 'notification' / 'wechat_personal_push.py'
    enterprise_script = project_root / 'src' / 'notification' / 'wechat_push.py'
    
    # 检查是否启用个人微信推送
    personal_enabled = push_settings.get('personal_wechat', {}).get('enabled', True)
    enterprise_enabled = push_settings.get('enterprise_wechat', {}).get('enabled', False)
    
    print(f"📋 推送配置:")
    print(f"  个人微信: {'✅ 启用' if personal_enabled else '❌ 禁用'}")
    print(f"  企业微信群: {'✅ 启用' if enterprise_enabled else '❌ 禁用'}")
    print()
    
    success_count = 0
    total_count = 0
    
    # 执行个人微信推送
    if personal_enabled:
        total_count += 1
        print("📱 开始个人微信推送...")
        if run_push_script(personal_script, "个人微信"):
            success_count += 1
        print()
    
    # 执行企业微信群推送
    if enterprise_enabled:
        total_count += 1
        print("🏢 开始企业微信群推送...")
        if run_push_script(enterprise_script, "企业微信群"):
            success_count += 1
        print()
    
    # 总结结果
    if total_count == 0:
        print("⭕ 未启用任何推送方式")
        return 1
    elif success_count == total_count:
        print(f"🎉 推送完成！成功 {success_count}/{total_count}")
        return 0
    else:
        print(f"⚠️  部分推送失败！成功 {success_count}/{total_count}")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
