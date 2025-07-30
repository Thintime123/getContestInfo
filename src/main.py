#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
比赛信息爬虫主程序
收集各大编程比赛平台的比赛信息，并保存为JSON格式
支持后续自动推送到微信群功能
"""

import json
import os
from datetime import datetime, timedelta
import traceback

# 导入各平台爬虫模块
try:
    from crawlers import luogu
    from crawlers import codeforces
    from crawlers import hdu
    from crawlers import atcoder
    from crawlers import nowcoder
    from utils import contest_filter
except ImportError as e:
    print(f"导入模块失败: {e}")
    exit(1)

def is_contest_not_started(contest_data):
    """
    判断比赛是否未开始
    contest_data: 可以是比赛字典或时间字符串
    """
    # 如果传入的是字符串（旧接口兼容）
    if isinstance(contest_data, str):
        contest_time_str = contest_data
        if not contest_time_str or contest_time_str == 'Unknown' or contest_time_str == '时间未知':
            return False
        
        try:
            # 提取开始时间
            import re
            time_pattern = r'(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}(?::\d{2})?)'
            match = re.search(time_pattern, contest_time_str)
            
            if match:
                start_time_str = match.group(1)
                # 处理不同的时间格式
                try:
                    start_time = datetime.strptime(start_time_str, '%Y-%m-%d %H:%M:%S')
                except ValueError:
                    start_time = datetime.strptime(start_time_str, '%Y-%m-%d %H:%M')
                
                now = datetime.now()
                # 只返回真正未开始的比赛（开始时间在当前时间之后）
                return start_time > now
            
            return False
        except Exception as e:
            print(f"解析时间失败: {contest_time_str}, 错误: {e}")
            return False
    
    # 如果传入的是字典（新接口）
    elif isinstance(contest_data, dict):
        # 优先使用新格式的 contest_time
        if 'contest_time' in contest_data:
            return is_contest_not_started(contest_data['contest_time'])
        
        # 兼容旧格式的 start_time
        elif 'start_time' in contest_data:
            start_time_str = contest_data['start_time']
            if not start_time_str or start_time_str == 'Unknown':
                return False
            
            try:
                # 清理时区信息（如 +0900）
                import re
                clean_time_str = re.sub(r'[+\-]\d{2}:?\d{2}', '', start_time_str).strip()
                
                # 尝试不同的时间格式
                start_time = None
                time_formats = [
                    '%Y-%m-%d %H:%M:%S',
                    '%Y-%m-%d %H:%M',
                ]
                
                for fmt in time_formats:
                    try:
                        start_time = datetime.strptime(clean_time_str, fmt)
                        break
                    except ValueError:
                        continue
                
                if start_time:
                    now = datetime.now()
                    return start_time > now
                else:
                    print(f"无法解析时间格式: {start_time_str}")
                    return False
                    
            except Exception as e:
                print(f"解析start_time失败: {start_time_str}, 错误: {e}")
                return False
        
        return False
    
    return False

def get_platform_contests(platform_name, get_contests_func, max_contests=3):
    """
    获取指定平台的比赛信息
    
    Args:
        platform_name: 平台名称
        get_contests_func: 获取比赛的函数
        max_contests: 最大比赛数量
    
    Returns:
        list: 比赛信息列表
    """
    print(f"\n🔍 正在获取 {platform_name} 比赛信息...")
    
    try:
        all_contests = get_contests_func()
        
        if not all_contests:
            print(f"❌ {platform_name}: 未找到任何比赛")
            return []
        
        # 筛选未开始的比赛
        upcoming_contests = []
        for contest in all_contests:
            if is_contest_not_started(contest):
                upcoming_contests.append(contest)
        
        # 限制数量
        upcoming_contests = upcoming_contests[:max_contests]
        
        print(f"✅ {platform_name}: 找到 {len(upcoming_contests)} 场未开始的比赛")
        
        # 为每个比赛添加平台信息
        for contest in upcoming_contests:
            contest['platform'] = platform_name
        
        return upcoming_contests
        
    except Exception as e:
        print(f"❌ {platform_name} 获取失败: {e}")
        print(f"错误详情: {traceback.format_exc()}")
        return []

def get_display_time(contest):
    """获取用于显示的比赛时间字符串"""
    # 如果已经有 contest_time 字段，直接使用
    if 'contest_time' in contest and contest['contest_time'] != 'Unknown':
        return contest['contest_time']
    
    # 否则从 start_time 和 end_time 构造
    start_time = contest.get('start_time', 'Unknown')
    end_time = contest.get('end_time', 'Unknown')
    
    if start_time == 'Unknown':
        return 'Unknown'
    
    # 清理 start_time 的时区信息
    try:
        import re
        clean_start_time = re.sub(r'[+\-]\d{2}:?\d{2}', '', start_time).strip()
    except:
        clean_start_time = start_time
    
    if end_time == 'Unknown':
        return f"{clean_start_time} 至 时间待定"
    
    # 清理 end_time 的时区信息
    try:
        clean_end_time = re.sub(r'[+\-]\d{2}:?\d{2}', '', end_time).strip()
    except:
        clean_end_time = end_time
    
    return f"{clean_start_time} 至 {clean_end_time}"

def collect_all_contests():
    """
    收集所有平台的比赛信息
    
    Returns:
        dict: 包含所有平台比赛信息的字典
    """
    print("🚀 开始收集各平台比赛信息...")
    print("=" * 60)
    
    all_contests = {
        'update_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'platforms': {},
        'total_contests': 0,
        'summary': []
    }
    
    # 定义平台配置（按推送顺序排列）
    platforms = [
        ('Codeforces', codeforces.get_codeforces_contests),
        ('AtCoder', atcoder.get_atcoder_contests),
        ('牛客网', nowcoder.get_nowcoder_contests),
        ('洛谷', luogu.get_luogu_contests),
        ('HDU OJ', hdu.get_hdu_contests)
    ]
    
    for platform_name, get_func in platforms:
        contests = get_platform_contests(platform_name, get_func, max_contests=3)
        
        # 应用时间筛选
        if contests:
            # 创建平台映射关系用于筛选
            platform_key_map = {
                'Codeforces': 'codeforces',
                'AtCoder': 'atcoder', 
                '牛客网': 'nowcoder',
                '洛谷': 'luogu',
                'HDU OJ': 'hdu'
            }
            
            platform_key = platform_key_map.get(platform_name, platform_name.lower())
            contests = contest_filter.filter_contests_by_time(contests, platform_name)
        
        if contests:
            all_contests['platforms'][platform_name] = {
                'count': len(contests),
                'contests': contests
            }
            all_contests['total_contests'] += len(contests)
            
            # 添加到总结中
            for contest in contests:
                # 确保有统一的 contest_time 字段用于显示
                display_time = get_display_time(contest)
                
                all_contests['summary'].append({
                    'platform': platform_name,
                    'name': contest.get('name', 'Unknown'),
                    'contest_time': display_time,
                    'status': contest.get('status', 'Unknown'),
                    'contest_url': contest.get('contest_url', 'Unknown')
                })
        else:
            all_contests['platforms'][platform_name] = {
                'count': 0,
                'contests': []
            }
    
    # 按比赛开始时间排序总结
    try:
        all_contests['summary'].sort(key=lambda x: extract_start_time_from_contest(x))
    except Exception as e:
        print(f"排序失败: {e}")
    
    return all_contests

def extract_start_time_from_contest(contest):
    """从比赛字典中提取开始时间用于排序"""
    # 优先使用 contest_time
    if 'contest_time' in contest:
        return extract_start_time(contest['contest_time'])
    
    # 兼容旧格式的 start_time
    elif 'start_time' in contest:
        start_time_str = contest['start_time']
        if not start_time_str or start_time_str == 'Unknown':
            return datetime.max
        
        try:
            # 清理时区信息
            import re
            clean_time_str = re.sub(r'[+\-]\d{2}:?\d{2}', '', start_time_str).strip()
            
            # 尝试不同的时间格式
            time_formats = [
                '%Y-%m-%d %H:%M:%S',
                '%Y-%m-%d %H:%M',
            ]
            
            for fmt in time_formats:
                try:
                    return datetime.strptime(clean_time_str, fmt)
                except ValueError:
                    continue
            
            return datetime.max
        except:
            return datetime.max
    
    return datetime.max

def extract_start_time(contest_time_str):
    """提取比赛开始时间用于排序"""
    if not contest_time_str or contest_time_str in ['Unknown', '时间未知']:
        return datetime.max
    
    try:
        import re
        time_pattern = r'(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}(?::\d{2})?)'
        match = re.search(time_pattern, contest_time_str)
        
        if match:
            start_time_str = match.group(1)
            try:
                return datetime.strptime(start_time_str, '%Y-%m-%d %H:%M:%S')
            except ValueError:
                return datetime.strptime(start_time_str, '%Y-%m-%d %H:%M')
    except:
        pass
    
    return datetime.max

def save_to_json(data, filename=None):
    """
    保存数据到JSON文件
    
    Args:
        data: 要保存的数据
        filename: 文件名
    """
    try:
        # 如果没有指定文件名，使用项目数据目录
        if filename is None:
            import os
            # 从 src/main.py 回到项目根目录，然后到 data 目录
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            data_dir = os.path.join(project_root, 'data')
            filename = os.path.join(data_dir, 'contests_data.json')
            
        # 确保目录存在
        import os
        os.makedirs(os.path.dirname(filename) if os.path.dirname(filename) else '.', exist_ok=True)
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"💾 数据已保存到: {filename}")
        return True
    except Exception as e:
        print(f"❌ 保存文件失败: {e}")
        return False

def print_summary(data):
    """打印收集结果的摘要"""
    print("\n" + "=" * 60)
    print("📊 比赛信息收集结果摘要")
    print("=" * 60)
    
    print(f"🕒 更新时间: {data['update_time']}")
    print(f"🏆 总计比赛: {data['total_contests']} 场")
    print()
    
    # 打印各平台统计
    print("📈 各平台统计:")
    for platform, info in data['platforms'].items():
        count = info['count']
        status = "✅" if count > 0 else "⭕"
        print(f"  {status} {platform}: {count} 场比赛")
    
    print()
    
    # 打印即将开始的比赛
    if data['summary']:
        print("🔥 即将开始的比赛 (按时间排序):")
        print("-" * 60)
        
        for i, contest in enumerate(data['summary'][:10], 1):  # 最多显示10场
            print(f"{i:2d}. 【{contest['platform']}】{contest['name']}")
            print(f"    ⏰ {contest['contest_time']}")
            print(f"    🔗 {contest['contest_url']}")
            print()
    else:
        print("⭕ 暂无即将开始的比赛")

def create_wechat_message(data):
    """
    创建适合微信群发送的消息格式
    
    Args:
        data: 比赛数据
    
    Returns:
        str: 格式化的消息文本
    """
    if data['total_contests'] == 0:
        return f"📢 【比赛提醒】\n🕒 今日暂无即将开始的编程比赛\n\n{contest_filter.get_filter_status_message()}"
    
    message = f"📢 【比赛提醒】\n🕒 更新时间: {data['update_time']}\n🏆 共找到 {data['total_contests']} 场即将开始的比赛\n{contest_filter.get_filter_status_message()}\n\n"
    
    # 按指定顺序推送平台信息（只推送有比赛的平台）
    platform_order = ['Codeforces', 'AtCoder', '牛客网', '洛谷', 'HDU OJ']
    
    for platform in platform_order:
        if platform in data['platforms'] and data['platforms'][platform]['count'] > 0:
            info = data['platforms'][platform]
            message += f"🔥 {platform} ({info['count']}场):\n"
            for contest in info['contests']:
                display_time = get_display_time(contest)
                message += f"  • {contest['name']}\n"
                message += f"    ⏰ {display_time}\n"
                message += f"    🔗 {contest['contest_url']}\n\n"
    
    message += "💪 祝大家比赛顺利！"
    return message

def save_wechat_message(data, filename=None):
    """保存微信消息到文本文件"""
    try:
        if filename is None:
            import os
            # 从 src/main.py 回到项目根目录，然后到 data 目录
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            data_dir = os.path.join(project_root, 'data')
            filename = os.path.join(data_dir, 'wechat_message.txt')
        
        message = create_wechat_message(data)
        # 确保目录存在
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(message)
        print(f"💬 微信消息已保存到: {filename}")
        return True
    except Exception as e:
        print(f"❌ 保存微信消息失败: {e}")
        return False

def main():
    """主函数"""
    print("🎯 比赛信息爬虫启动")
    print(f"📅 当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        # 收集所有比赛信息
        contests_data = collect_all_contests()
        
        # 保存到JSON文件
        json_saved = save_to_json(contests_data)
        
        # 保存微信消息
        wechat_saved = save_wechat_message(contests_data)
        
        # 打印摘要
        print_summary(contests_data)
        
        # 创建状态报告
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        data_dir = os.path.join(project_root, 'data')
        status_file = os.path.join(data_dir, 'crawler_status.json')
        status_data = {
            'last_run': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'success': json_saved and wechat_saved,
            'total_contests': contests_data['total_contests'],
            'platforms_status': {name: info['count'] for name, info in contests_data['platforms'].items()}
        }
        
        with open(status_file, 'w', encoding='utf-8') as f:
            json.dump(status_data, f, ensure_ascii=False, indent=2)
        
        print(f"\n✅ 爬虫运行完成! 状态信息已保存到: {status_file}")
        
        return contests_data
        
    except Exception as e:
        print(f"❌ 程序运行出错: {e}")
        print(f"错误详情: {traceback.format_exc()}")
        return None

if __name__ == "__main__":
    main()
