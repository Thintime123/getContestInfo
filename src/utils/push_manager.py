#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
推送配置管理脚本
"""

import json
import os
from pathlib import Path

def get_project_root():
    """获取项目根目录"""
    # 从 src/utils/push_manager.py 回到项目根目录
    return Path(__file__).parent.parent.parent

def load_current_config():
    """加载当前配置"""
    config_file = get_project_root() / 'config' / 'push_config.json'
    
    if config_file.exists():
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    
    # 默认配置
    return {
        "push_settings": {
            "personal_wechat": {
                "enabled": True,
                "description": "个人微信推送（Server酱、钉钉、飞书）"
            },
            "enterprise_wechat": {
                "enabled": False,
                "description": "企业微信群推送"
            }
        },
        "instructions": [
            "推送配置说明：",
            "1. personal_wechat.enabled = true: 启用个人微信推送",
            "2. enterprise_wechat.enabled = true: 启用企业微信群推送",
            "3. 两者都可以同时启用，实现双重推送",
            "4. 默认只启用个人微信推送"
        ]
    }

def save_config(config):
    """保存配置"""
    config_file = get_project_root() / 'config' / 'push_config.json'
    config_file.parent.mkdir(exist_ok=True)
    
    try:
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"❌ 保存配置失败: {e}")
        return False

def display_current_config(config):
    """显示当前配置"""
    settings = config.get('push_settings', {})
    
    print("📋 当前推送配置:")
    print("-" * 40)
    
    personal = settings.get('personal_wechat', {})
    enterprise = settings.get('enterprise_wechat', {})
    
    print(f"1. 个人微信推送: {'✅ 启用' if personal.get('enabled') else '❌ 禁用'}")
    print(f"   {personal.get('description', '')}")
    print()
    print(f"2. 企业微信群推送: {'✅ 启用' if enterprise.get('enabled') else '❌ 禁用'}")
    print(f"   {enterprise.get('description', '')}")
    print()

def main():
    """主函数"""
    print("🔧 推送配置管理")
    print("=" * 50)
    
    # 加载当前配置
    config = load_current_config()
    
    while True:
        display_current_config(config)
        
        print("请选择操作:")
        print("1. 仅个人微信推送（默认）")
        print("2. 仅企业微信群推送")
        print("3. 两者都推送")
        print("4. 禁用所有推送")
        print("5. 保存并退出")
        print("6. 不保存退出")
        
        choice = input("\n请输入选择 (1-6): ").strip()
        
        if choice == '1':
            config['push_settings']['personal_wechat']['enabled'] = True
            config['push_settings']['enterprise_wechat']['enabled'] = False
            print("✅ 配置已更新：仅个人微信推送")
            
        elif choice == '2':
            config['push_settings']['personal_wechat']['enabled'] = False
            config['push_settings']['enterprise_wechat']['enabled'] = True
            print("✅ 配置已更新：仅企业微信群推送")
            
        elif choice == '3':
            config['push_settings']['personal_wechat']['enabled'] = True
            config['push_settings']['enterprise_wechat']['enabled'] = True
            print("✅ 配置已更新：两者都推送")
            
        elif choice == '4':
            config['push_settings']['personal_wechat']['enabled'] = False
            config['push_settings']['enterprise_wechat']['enabled'] = False
            print("✅ 配置已更新：禁用所有推送")
            
        elif choice == '5':
            if save_config(config):
                print("💾 配置已保存！")
                break
            else:
                print("❌ 保存失败，请重试")
                
        elif choice == '6':
            print("🚪 退出，未保存更改")
            break
            
        else:
            print("❌ 无效选择，请重新输入")
        
        print()

if __name__ == "__main__":
    main()
