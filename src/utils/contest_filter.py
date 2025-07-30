#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
比赛筛选工具
根据配置筛选比赛信息
"""

import json
import os
from datetime import datetime, timedelta
from pathlib import Path


def get_project_root():
    """获取项目根目录"""
    # 从 src/utils/contest_filter.py 回到项目根目录
    return Path(__file__).parent.parent.parent


def load_contest_filter_config():
    """加载比赛筛选配置"""
    config_file = get_project_root() / 'config' / 'push_config.json'
    
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        contest_filter = config.get('contest_filter', {})
        return {
            'filter_by_days': contest_filter.get('filter_by_days', True),
            'days_range': contest_filter.get('days_range', 3)
        }
    except Exception as e:
        print(f"⚠️  加载筛选配置失败: {e}")
        print("使用默认配置：筛选最近3天的比赛")
        return {
            'filter_by_days': True,
            'days_range': 3
        }


def parse_contest_time(time_str, platform=''):
    """解析比赛时间字符串为 datetime 对象"""
    if not time_str or time_str == 'Unknown':
        return None
    
    # 清理时间字符串
    cleaned_time = time_str.replace('+0900', '').replace('JST', '').replace('+0800', '').replace('CST', '').strip()
    
    # 常见的时间格式
    time_formats = [
        '%Y-%m-%d %H:%M:%S',
        '%Y-%m-%d %H:%M',
        '%Y/%m/%d %H:%M:%S',
        '%Y/%m/%d %H:%M',
        '%m/%d/%Y %H:%M',
        '%d/%m/%Y %H:%M',
        '%Y年%m月%d日 %H:%M',
        '%Y年%m月%d日 %H时%M分',
        '%Y-%m-%d',
        '%Y/%m/%d',
    ]
    
    for fmt in time_formats:
        try:
            return datetime.strptime(cleaned_time, fmt)
        except ValueError:
            continue
    
    # 如果所有格式都失败，尝试提取日期部分
    try:
        import re
        # 提取 YYYY-MM-DD 格式的日期
        date_match = re.search(r'(\d{4}[-/]\d{1,2}[-/]\d{1,2})', cleaned_time)
        if date_match:
            date_str = date_match.group(1).replace('/', '-')
            return datetime.strptime(date_str, '%Y-%m-%d')
    except:
        pass
    
    print(f"⚠️  无法解析时间格式: {time_str} (平台: {platform})")
    return None


def is_contest_in_range(contest, days_range, platform=''):
    """判断比赛是否在指定天数范围内"""
    # 尝试多种时间字段
    start_time_str = contest.get('start_time', '')
    
    # 如果没有 start_time，尝试从 contest_time 中提取
    if not start_time_str or start_time_str == 'Unknown':
        contest_time = contest.get('contest_time', '')
        if contest_time and contest_time != 'Unknown':
            # 从 "2025-07-31 22:35:00 至 2025-08-01 00:35:00" 格式中提取开始时间
            if ' 至 ' in contest_time:
                start_time_str = contest_time.split(' 至 ')[0].strip()
            else:
                start_time_str = contest_time
    
    start_time = parse_contest_time(start_time_str, platform)
    
    if not start_time:
        # 如果无法解析时间，保守地包含在内
        return True
    
    now = datetime.now()
    cutoff_time = now + timedelta(days=days_range)
    
    # 比赛开始时间在当前时间之后，且在指定天数范围内
    return now <= start_time <= cutoff_time


def filter_contests_by_time(contests, platform=''):
    """根据配置筛选比赛"""
    config = load_contest_filter_config()
    
    # 如果不启用时间筛选，返回所有比赛
    if not config['filter_by_days']:
        print(f"📋 {platform} 筛选配置: 推送所有比赛 (共 {len(contests)} 场)")
        return contests
    
    # 筛选指定天数内的比赛
    days_range = config['days_range']
    filtered_contests = []
    
    for contest in contests:
        if is_contest_in_range(contest, days_range, platform):
            filtered_contests.append(contest)
    
    print(f"📋 {platform} 筛选配置: 推送最近 {days_range} 天内的比赛 (原始: {len(contests)} 场, 筛选后: {len(filtered_contests)} 场)")
    
    return filtered_contests


def filter_all_platform_contests(contests_data):
    """筛选所有平台的比赛数据"""
    print("🔍 开始筛选比赛信息...")
    
    filtered_data = {}
    
    # 平台映射
    platform_map = {
        'codeforces': 'Codeforces',
        'atcoder': 'AtCoder',
        'nowcoder': 'Nowcoder',
        'luogu': 'Luogu',
        'hdu': 'HDU'
    }
    
    for platform_key, contests in contests_data.items():
        if contests:  # 只处理非空的比赛列表
            platform_name = platform_map.get(platform_key, platform_key)
            filtered_contests = filter_contests_by_time(contests, platform_name)
            filtered_data[platform_key] = filtered_contests
        else:
            filtered_data[platform_key] = contests  # 保持空列表
    
    return filtered_data


def get_filter_status_message():
    """获取当前筛选状态的消息"""
    config = load_contest_filter_config()
    
    if config['filter_by_days']:
        return f"📅 当前推送设置: 最近 {config['days_range']} 天内的比赛"
    else:
        return "📅 当前推送设置: 所有比赛信息"


if __name__ == "__main__":
    # 测试筛选功能
    print("比赛筛选工具测试")
    print("=" * 50)
    
    config = load_contest_filter_config()
    print(f"筛选配置: {config}")
    print(get_filter_status_message())
    
    # 测试时间解析
    test_times = [
        "2025-07-30 20:00:00",
        "2025-08-01 14:30",
        "2025年8月2日 15:00",
        "Unknown"
    ]
    
    print("\n时间解析测试:")
    for time_str in test_times:
        parsed_time = parse_contest_time(time_str)
        print(f"  {time_str} -> {parsed_time}")
