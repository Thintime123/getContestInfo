import requests
from bs4 import BeautifulSoup
import time
import json
import re
from datetime import datetime

def get_atcoder_contests():
    """获取 AtCoder 比赛信息"""
    
    url = 'https://atcoder.jp/contests/'
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9,ja;q=0.8,zh-CN;q=0.7,zh;q=0.6',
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
        
        # 添加延迟避免被限制
        time.sleep(2)
        
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        # print(f"页面标题: {soup.title.text if soup.title else '无标题'}")
        
        # 查找比赛数据 - 根据您提供的HTML结构
        contests = []
        
        # 方法1: 查找即将进行的比赛表格
        upcoming_table = soup.find('div', id='contest-table-upcoming')
        if upcoming_table:
            # print("找到即将进行的比赛表格")
            upcoming_contests = parse_atcoder_table(upcoming_table, 'upcoming')
            contests.extend(upcoming_contests)
        
        # 方法2: 查找正在进行的比赛表格
        active_table = soup.find('div', id='contest-table-active')
        if active_table:
            # print("找到正在进行的比赛表格")
            active_contests = parse_atcoder_table(active_table, 'active')
            contests.extend(active_contests)
        
        # 方法3: 如果没找到特定的div，尝试查找表格
        if not contests:
            print("未找到特定的比赛表格，尝试通用方法...")
            tables = soup.find_all('table', class_=['table', 'table-default', 'table-striped'])
            
            for table in tables:
                # 检查表格是否包含比赛信息
                headers = table.find_all('th')
                if any('contest' in th.get_text().lower() or 'start time' in th.get_text().lower() for th in headers):
                    table_contests = parse_atcoder_table_direct(table)
                    contests.extend(table_contests)
        
        # 按开始时间排序
        contests = sort_atcoder_contests_by_time(contests)
        
        # print(f"筛选出 {len(contests)} 场正在进行或即将开始的比赛")
        return contests
        
    except requests.exceptions.RequestException as e:
        print(f"网络请求错误: {e}")
        return []
    except Exception as e:
        print(f"发生错误: {e}")
        return []

def parse_atcoder_table(table_container, contest_type):
    """解析 AtCoder 比赛表格容器"""
    contests = []
    
    try:
        # 查找表格
        table = table_container.find('table')
        if not table:
            return contests
        
        # 查找表格行
        rows = table.find('tbody').find_all('tr') if table.find('tbody') else table.find_all('tr')[1:]
        
        for row in rows:
            try:
                contest_info = parse_atcoder_contest_row(row, contest_type)
                if contest_info:
                    contests.append(contest_info)
                    # print(f"添加{contest_type}比赛: {contest_info['name']}")
            except Exception as e:
                print(f"解析比赛行时出错: {e}")
                continue
                
    except Exception as e:
        print(f"解析表格容器时出错: {e}")
    
    return contests

def parse_atcoder_table_direct(table):
    """直接解析 AtCoder 表格"""
    contests = []
    
    try:
        rows = table.find('tbody').find_all('tr') if table.find('tbody') else table.find_all('tr')[1:]
        
        for row in rows:
            try:
                contest_info = parse_atcoder_contest_row(row, 'unknown')
                if contest_info:
                    contests.append(contest_info)
            except Exception as e:
                continue
                
    except Exception as e:
        print(f"直接解析表格时出错: {e}")
    
    return contests

def parse_atcoder_contest_row(row, contest_type):
    """解析单个 AtCoder 比赛行"""
    try:
        cells = row.find_all(['td', 'th'])
        
        if len(cells) < 3:  # 确保有足够的列
            return None
        
        contest_info = {
            'name': 'Unknown',
            'start_time': 'Unknown',
            'duration': 'Unknown',
            'status': contest_type,
            'contest_url': 'Unknown'
        }
        
        # 根据 AtCoder 的表格结构解析
        for i, cell in enumerate(cells):
            cell_text = cell.get_text().strip()
            
            if i == 0:  # 第一列通常是开始时间
                contest_info['start_time'] = cell_text
                
            elif i == 1:  # 第二列通常是比赛名称和链接
                # 查找比赛链接
                link = cell.find('a')
                if link:
                    contest_info['name'] = link.get_text().strip()
                    href = link.get('href', '')
                    
                    # 构建完整URL
                    if href.startswith('/contests/'):
                        contest_info['contest_url'] = f"https://atcoder.jp{href}"
                    elif href.startswith('http'):
                        contest_info['contest_url'] = href
                else:
                    contest_info['name'] = cell_text
                    
            elif i == 2:  # 第三列可能是持续时间
                contest_info['duration'] = cell_text
        
        # 计算结束时间
        contest_info['end_time'] = calculate_end_time(contest_info['start_time'], contest_info['duration'])
        
        # 统一状态格式
        contest_info['status'] = '即将开始' if contest_type == 'upcoming' else '进行中' if contest_type == 'active' else '未知'
        
        # 只返回有效的比赛信息
        if contest_info['name'] != 'Unknown' and contest_info['name']:
            return contest_info
        else:
            return None
            
    except Exception as e:
        print(f"解析比赛行详细错误: {e}")
        return None

def calculate_end_time(start_time_str, duration_str):
    """计算结束时间"""
    try:
        if start_time_str == 'Unknown' or duration_str == 'Unknown':
            return 'Unknown'
        
        # 解析开始时间
        cleaned_start_time = start_time_str.replace('+0900', '').replace('JST', '').strip()

        start_time = None
        
        time_formats = [
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%d %H:%M',
        ]
        
        for fmt in time_formats:
            try:
                start_time = datetime.strptime(cleaned_start_time, fmt)
                break
            except ValueError:
                continue
        
        if not start_time:
            return 'Unknown'
        
        # 解析持续时间 (格式如 "01:40" 或 "240:00")
        if ':' in duration_str:
            time_parts = duration_str.split(':')
            hours = int(time_parts[0])
            minutes = int(time_parts[1]) if len(time_parts) > 1 else 0
            
            # 计算结束时间
            from datetime import timedelta
            end_time = start_time + timedelta(hours=hours, minutes=minutes)
            return end_time.strftime('%Y-%m-%d %H:%M:%S')
        
        return 'Unknown'
        
    except Exception:
        return 'Unknown'

def is_future_atcoder_contest(start_time_str):
    """判断 AtCoder 比赛是否是未来的比赛"""
    if start_time_str == 'Unknown' or not start_time_str:
        return False
    
    try:
        # AtCoder 时间格式通常是: "2025-07-22 21:00:00+0900" 或类似格式
        time_formats = [
            '%Y-%m-%d %H:%M:%S%z',
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%d %H:%M',
            '%m/%d/%Y %H:%M',
            '%d/%m/%Y %H:%M'
        ]
        
        # 清理时间字符串
        cleaned_time = start_time_str.replace('+0900', '').replace('JST', '').strip()
        
        contest_time = None
        for fmt in time_formats:
            try:
                contest_time = datetime.strptime(cleaned_time, fmt)
                break
            except ValueError:
                continue
        
        if contest_time:
            now = datetime.now()
            return contest_time > now
        else:
            # 如果无法解析时间，保守地认为是未来比赛
            return True
            
    except Exception:
        return True

def sort_atcoder_contests_by_time(contests):
    """按开始时间排序 AtCoder 比赛"""
    def get_sort_key(contest):
        start_time_str = contest.get('start_time', '')
        if start_time_str == 'Unknown' or not start_time_str:
            return datetime.max  # 未知时间放在最后
        
        try:
            # 清理和解析时间
            cleaned_time = start_time_str.replace('+0900', '').replace('JST', '').strip()
            
            time_formats = [
                '%Y-%m-%d %H:%M:%S',
                '%Y-%m-%d %H:%M',
                '%Y/%m/%d %H:%M',
                '%m/%d/%Y %H:%M',
                '%d/%m/%Y %H:%M'
            ]
            
            for fmt in time_formats:
                try:
                    return datetime.strptime(cleaned_time, fmt)
                except ValueError:
                    continue
            
            return datetime.max
        except Exception:
            return datetime.max
    
    try:
        return sorted(contests, key=get_sort_key)
    except Exception:
        return contests

def display_atcoder_contests(contests):
    """显示 AtCoder 比赛信息"""
    if not contests:
        print("未找到任何正在进行或即将开始的比赛信息")
        return
    
    print(f"\n找到 {len(contests)} 场 AtCoder 正在进行或即将开始的比赛:")
    print("=" * 80)
    
    for i, contest in enumerate(contests, 1):
        print(f"比赛 {i}:")
        print(f"  名称: {contest['name']}")
        print(f"  开始时间: {contest['start_time']}")
        print(f"  结束时间: {contest['end_time']}")
        print(f"  状态: {contest['status']}")
        
        if contest.get('contest_url') and contest['contest_url'] != 'Unknown':
            print(f"  比赛链接: {contest['contest_url']}")
        
        print("-" * 80)

def save_atcoder_contests_to_file(contests, filename=None):
    """保存 AtCoder 比赛信息到文件"""
    try:
        # 如果没有指定文件名，使用项目数据目录
        if filename is None:
            import os
            # 从 src/crawlers/atcoder.py 回到项目根目录，然后到 data 目录
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            data_dir = os.path.join(project_root, 'data')
            filename = os.path.join(data_dir, 'atcoder_contests.json')
        
        # 确保目录存在
        import os
        os.makedirs(os.path.dirname(filename) if os.path.dirname(filename) else '.', exist_ok=True)
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(contests, f, ensure_ascii=False, indent=2)
        # print(f"比赛信息已保存到 {filename}")
    except Exception as e:
        print(f"保存文件时出错: {e}")

if __name__ == "__main__":
    # print("AtCoder 比赛信息爬虫")
    # print("=" * 50)
    
    contests = get_atcoder_contests()
    display_atcoder_contests(contests)
    
    # 保存结果
    if contests:
        save_atcoder_contests_to_file(contests)
    else:
        print("\n未获取到比赛信息，可能的原因:")
        print("1. 网络连接问题")
        print("2. AtCoder 网站结构发生变化")
        print("3. 当前没有正在进行或即将开始的比赛")
        print("4. 访问被限制或需要验证")
