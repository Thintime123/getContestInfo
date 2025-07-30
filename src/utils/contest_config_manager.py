#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
比赛筛选配置管理工具
允许用户交互式地配置比赛筛选选项
"""

import json
import os
from pathlib import Path


def get_project_root():
    """获取项目根目录"""
    # 从 src/utils/contest_config_manager.py 回到项目根目录
    return Path(__file__).parent.parent.parent


def load_config():
    """加载当前配置"""
    config_file = get_project_root() / 'config' / 'push_config.json'
    
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ 加载配置文件失败: {e}")
        return None


def save_config(config):
    """保存配置"""
    config_file = get_project_root() / 'config' / 'push_config.json'
    
    try:
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"❌ 保存配置文件失败: {e}")
        return False


def display_current_config(config):
    """显示当前配置"""
    print("\n📋 当前配置状态:")
    print("=" * 50)
    
    # 推送设置
    push_settings = config.get('push_settings', {})
    personal_enabled = push_settings.get('personal_wechat', {}).get('enabled', False)
    enterprise_enabled = push_settings.get('enterprise_wechat', {}).get('enabled', False)
    
    print("📱 推送设置:")
    print(f"  个人微信推送: {'✅ 启用' if personal_enabled else '❌ 禁用'}")
    print(f"  企业微信群推送: {'✅ 启用' if enterprise_enabled else '❌ 禁用'}")
    
    # 筛选设置
    contest_filter = config.get('contest_filter', {})
    filter_enabled = contest_filter.get('filter_by_days', True)
    days_range = contest_filter.get('days_range', 3)
    
    print("\n🔍 比赛筛选设置:")
    if filter_enabled:
        print(f"  筛选模式: ✅ 启用 (最近 {days_range} 天内的比赛)")
    else:
        print("  筛选模式: ❌ 禁用 (推送所有比赛)")
    
    print()


def configure_contest_filter():
    """配置比赛筛选选项"""
    config = load_config()
    if not config:
        return False
    
    display_current_config(config)
    
    print("🔧 比赛筛选配置")
    print("=" * 50)
    print("请选择筛选模式:")
    print("1) 推送所有爬取到的比赛信息")
    print("2) 只推送最近几天内的比赛")
    print("3) 返回主菜单")
    print()
    
    try:
        choice = input("请输入选项 (1-3): ").strip()
        
        if choice == '1':
            # 禁用时间筛选
            config.setdefault('contest_filter', {})['filter_by_days'] = False
            print("✅ 已设置为推送所有比赛信息")
            
        elif choice == '2':
            # 启用时间筛选
            config.setdefault('contest_filter', {})['filter_by_days'] = True
            
            print("\n请设置筛选天数范围:")
            print("推荐设置:")
            print("  1) 3天 (推荐，包含即将开始的比赛)")
            print("  2) 7天 (一周内的比赛)")
            print("  3) 30天 (一个月内的比赛)")
            print("  4) 自定义天数")
            
            days_choice = input("\n请输入选项 (1-4): ").strip()
            
            if days_choice == '1':
                days = 3
            elif days_choice == '2':
                days = 7
            elif days_choice == '3':
                days = 30
            elif days_choice == '4':
                while True:
                    try:
                        days = int(input("请输入自定义天数 (1-365): "))
                        if 1 <= days <= 365:
                            break
                        else:
                            print("❌ 请输入1-365之间的数字")
                    except ValueError:
                        print("❌ 请输入有效的数字")
            else:
                print("❌ 无效选项，使用默认值3天")
                days = 3
            
            config['contest_filter']['days_range'] = days
            print(f"✅ 已设置为推送最近 {days} 天内的比赛")
            
        elif choice == '3':
            return True
        else:
            print("❌ 无效选项")
            return True
        
        # 保存配置
        if save_config(config):
            print("💾 配置已保存成功！")
            print("\n📝 说明:")
            print("  - 新配置将在下次运行爬虫时生效")
            print("  - 可以通过修改 config/push_config.json 直接编辑配置")
        else:
            print("❌ 配置保存失败")
            
        return True
        
    except KeyboardInterrupt:
        print("\n\n⭕ 操作已取消")
        return True
    except Exception as e:
        print(f"❌ 操作失败: {e}")
        return True


def configure_push_settings():
    """配置推送设置"""
    config = load_config()
    if not config:
        return False
    
    display_current_config(config)
    
    print("📱 推送设置配置")
    print("=" * 50)
    print("请选择推送方式:")
    print("1) 只推送到个人微信 (Server酱)")
    print("2) 只推送到企业微信群")
    print("3) 同时推送到个人微信和企业微信群")
    print("4) 禁用所有推送")
    print("5) 返回主菜单")
    print()
    
    try:
        choice = input("请输入选项 (1-5): ").strip()
        
        push_settings = config.setdefault('push_settings', {})
        
        if choice == '1':
            push_settings.setdefault('personal_wechat', {})['enabled'] = True
            push_settings.setdefault('enterprise_wechat', {})['enabled'] = False
            print("✅ 已设置为只推送到个人微信")
            
        elif choice == '2':
            push_settings.setdefault('personal_wechat', {})['enabled'] = False
            push_settings.setdefault('enterprise_wechat', {})['enabled'] = True
            print("✅ 已设置为只推送到企业微信群")
            
        elif choice == '3':
            push_settings.setdefault('personal_wechat', {})['enabled'] = True
            push_settings.setdefault('enterprise_wechat', {})['enabled'] = True
            print("✅ 已设置为同时推送到两个平台")
            
        elif choice == '4':
            push_settings.setdefault('personal_wechat', {})['enabled'] = False
            push_settings.setdefault('enterprise_wechat', {})['enabled'] = False
            print("✅ 已禁用所有推送")
            
        elif choice == '5':
            return True
        else:
            print("❌ 无效选项")
            return True
        
        # 保存配置
        if save_config(config):
            print("💾 配置已保存成功！")
        else:
            print("❌ 配置保存失败")
            
        return True
        
    except KeyboardInterrupt:
        print("\n\n⭕ 操作已取消")
        return True
    except Exception as e:
        print(f"❌ 操作失败: {e}")
        return True


def main():
    """主菜单"""
    print("🔧 比赛推送配置管理工具")
    print("=" * 50)
    
    config = load_config()
    if not config:
        print("❌ 无法加载配置文件，请检查项目结构")
        return
    
    while True:
        try:
            display_current_config(config)
            
            print("🛠️  配置选项:")
            print("1) 配置比赛筛选设置")
            print("2) 配置推送方式设置")
            print("3) 查看当前配置")
            print("4) 退出")
            print()
            
            choice = input("请输入选项 (1-4): ").strip()
            
            if choice == '1':
                configure_contest_filter()
                config = load_config()  # 重新加载配置
                
            elif choice == '2':
                configure_push_settings()
                config = load_config()  # 重新加载配置
                
            elif choice == '3':
                continue  # 直接显示当前配置
                
            elif choice == '4':
                print("👋 再见！")
                break
                
            else:
                print("❌ 无效选项，请重新输入")
            
            print("\n" + "="*50 + "\n")
            
        except KeyboardInterrupt:
            print("\n\n👋 再见！")
            break
        except Exception as e:
            print(f"❌ 程序错误: {e}")
            break


if __name__ == "__main__":
    main()
