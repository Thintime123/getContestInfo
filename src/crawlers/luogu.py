import requests
from bs4 import BeautifulSoup
import time
import json
import re

import requests
from bs4 import BeautifulSoup
import time
import json
import re
import urllib.parse

def get_luogu_contests():
    """获取洛谷比赛信息"""
    
    url = 'https://www.luogu.com.cn/contest/list'
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none',
        'Cache-Control': 'max-age=0',
    }
    
    try:
        # print(f"正在访问: {url}")
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        # print(f"页面标题: {soup.title.text if soup.title else '无标题'}")
        
        # 查找页面中的JavaScript数据
        scripts = soup.find_all('script')
        for script in scripts:
            if script.string and 'window._feInjection' in script.string:
                try:
                    script_content = script.string
                    
                    # 查找window._feInjection的URL编码数据
                    pattern = r'window\._feInjection\s*=\s*JSON\.parse\(decodeURIComponent\("([^"]+)"\)\);'
                    match = re.search(pattern, script_content)
                    
                    if match:
                        encoded_data = match.group(1)
                        # print("找到编码的数据，正在解码...")
                        
                        # 解码URL编码的数据
                        decoded_data = urllib.parse.unquote(encoded_data)
                        
                        # 解析JSON
                        data = json.loads(decoded_data)
                        # print(f"数据解析成功，键: {list(data.keys())}")
                        
                        # 提取比赛数据
                        return parse_luogu_data(data)
                        
                except (json.JSONDecodeError, Exception) as e:
                    print(f"解析数据时出错: {e}")
                    continue
        
        print("未找到比赛数据")
        return []
        
    except requests.exceptions.RequestException as e:
        print(f"网络请求错误: {e}")
        return []
    except Exception as e:
        print(f"发生错误: {e}")
        return []

def parse_luogu_data(data):
    """解析洛谷数据"""
    contests = []
    
    try:
        # 从currentData中提取比赛信息
        current_data = data.get('currentData', {})
        contest_data = current_data.get('contests', {})
        contest_list = contest_data.get('result', [])
        
        # print(f"找到 {len(contest_list)} 场比赛")
        
        for contest in contest_list:
            if isinstance(contest, dict):
                contest_info = {
                    'name': contest.get('name', '未知'),
                    'contest_time': format_contest_time(contest.get('startTime'), contest.get('endTime')),
                    'status': get_contest_status(contest),
                    'contest_url': f"https://www.luogu.com.cn/contest/{contest.get('id', '')}" if contest.get('id') else 'Unknown'
                }
                contests.append(contest_info)
    
    except Exception as e:
        print(f"解析比赛数据时出错: {e}")
    
    return contests

def format_contest_time(start_timestamp, end_timestamp):
    """格式化比赛时间范围"""
    start_time = format_timestamp(start_timestamp)
    end_time = format_timestamp(end_timestamp)
    
    if start_time == "未知" or end_time == "未知":
        return "时间未知"
    
    return f"{start_time} 至 {end_time}"

def format_timestamp(timestamp):
    """格式化时间戳"""
    if not timestamp:
        return "未知"
    
    try:
        if isinstance(timestamp, (int, float)):
            from datetime import datetime
            dt = datetime.fromtimestamp(timestamp)
            return dt.strftime('%Y-%m-%d %H:%M:%S')
        else:
            return str(timestamp)
    except Exception as e:
        return str(timestamp)

def get_contest_status(contest):
    """获取比赛状态"""
    try:
        # 检查是否有直接的状态字段
        if 'status' in contest:
            return contest['status']
        
        # 根据时间判断状态
        start_time = contest.get('startTime')
        end_time = contest.get('endTime')
        
        if isinstance(start_time, (int, float)) and isinstance(end_time, (int, float)):
            import time
            now = time.time()
            if now < start_time:
                return "未开始"
            elif now > end_time:
                return "已结束"
            else:
                return "进行中"
        
        # 检查其他可能的状态指示器
        if contest.get('ended'):
            return "已结束"
        elif contest.get('started'):
            return "进行中"
        else:
            return "未开始"
            
    except Exception:
        return "未知"

def get_contest_type(contest):
    """获取比赛类型"""
    try:
        # 检查ruleType
        rule_type = contest.get('ruleType')
        if rule_type:
            type_mapping = {
                1: 'OI',
                2: 'ACM',
                3: 'IOI',
                4: '乐多',
                5: 'ICPC'
            }
            return type_mapping.get(rule_type, f'类型{rule_type}')
        
        # 检查其他类型字段
        if 'type' in contest:
            return contest['type']
        
        return "未知"
    except Exception:
        return "未知"

def display_contests(contests):
    """显示比赛信息"""
    if not contests:
        print("未找到任何比赛信息")
        return
    
    print(f"找到 {len(contests)} 场 luogu 比赛:")
    print("=" * 80)
    
    for i, contest in enumerate(contests, 1):
        print(f"比赛 {i}:")
        print(f"  名称: {contest['name']}")
        print(f"  比赛时间: {contest['contest_time']}")
        print(f"  状态: {contest['status']}")
        print(f"  比赛链接: {contest['contest_url']}")
        print("-" * 100)

if __name__ == "__main__":
    # print("洛谷比赛信息爬虫")
    print("=" * 80)
    
    contests = get_luogu_contests()
    display_contests(contests)
    
    # 保存结果
    if contests:
        try:
            filename = None
            # 如果没有指定文件名，使用项目数据目录
            if filename is None:
                import os
                # 从 src/crawlers/hdu.py 回到项目根目录，然后到 data 目录
                project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
                data_dir = os.path.join(project_root, 'data')
                filename = os.path.join(data_dir, 'luogu_contests.json')
                
            # 确保目录存在
            import os
            os.makedirs(os.path.dirname(filename) if os.path.dirname(filename) else '.', exist_ok=True)
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(contests, f, ensure_ascii=False, indent=2)
            # print(f"比赛信息已保存到 {filename}")
        except Exception as e:
            print(f"保存文件时出错: {e}")
    else:
        print("\n未获取到比赛信息")

