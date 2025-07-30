import requests
from bs4 import BeautifulSoup
import time
import json
import re
from datetime import datetime

def get_codeforces_contests():
    """获取 Codeforces 比赛信息"""
    
    # 首先尝试 Codeforces API
    api_url = 'https://codeforces.com/api/contest.list'
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'en-US,en;q=0.9,zh-CN;q=0.8,zh;q=0.7',
        'Referer': 'https://codeforces.com/contests',
        'Connection': 'keep-alive',
    }
    
    try:
        # print(f"正在访问 Codeforces API: {api_url}")
        
        # 添加延迟避免被限制
        time.sleep(1)
        
        response = requests.get(api_url, headers=headers, timeout=15)
        response.raise_for_status()
        
        # 解析 API 响应
        data = response.json()
        
        if data.get('status') == 'OK':
            contest_list = data.get('result', [])
            # print(f"API 成功返回 {len(contest_list)} 场比赛")
            
            contests = []
            current_time = time.time()
            
            for contest in contest_list:
                # 只处理未来的比赛 (BEFORE 阶段)
                phase = contest.get('phase', '')
                start_time = contest.get('startTimeSeconds')
                
                # 过滤条件：只要未来的比赛
                if phase == 'BEFORE' or (start_time and start_time > current_time):
                    contest_info = {
                        'name': contest.get('name', 'Unknown'),
                        'contest_time': format_codeforces_contest_time(contest.get('startTimeSeconds'), contest.get('durationSeconds')),
                        'status': '即将开始' if phase == 'BEFORE' else '未知',
                        'contest_url': f"https://codeforces.com/contest/{contest.get('id', '')}" if contest.get('id') else 'Unknown',
                        'start_time_timestamp': contest.get('startTimeSeconds', 0),  # 用于排序
                    }
                    contests.append(contest_info)
            
            # 按开始时间排序，最近的比赛在前面
            contests.sort(key=lambda x: x['start_time_timestamp'])
            
            # 只取前20场即将开始的比赛
            contests = contests[:20]
            
            # print(f"筛选出 {len(contests)} 场即将开始的比赛")
            return contests
        else:
            print(f"API 返回错误: {data.get('comment', 'Unknown error')}")
            
    except requests.exceptions.RequestException as e:
        print(f"API 请求失败: {e}")
    except json.JSONDecodeError as e:
        print(f"API 响应解析失败: {e}")
    except Exception as e:
        print(f"API 请求发生错误: {e}")
    
    # 如果 API 失败，尝试网页爬取（使用更强的反检测措施）
    # print("\nAPI 失败，尝试网页爬取...")
    return get_contests_from_webpage()

def get_contests_from_webpage():
    """从网页获取比赛信息（备用方法）"""
    
    url = 'https://codeforces.com/contests'
    
    # 更强的反检测措施
    headers = {
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'Accept-Language': 'en-US,en;q=0.9',
        'Accept-Encoding': 'gzip, deflate, br',
        'DNT': '1',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none',
        'Sec-Fetch-User': '?1',
        'Cache-Control': 'max-age=0',
    }
    
    try:
        # print(f"正在访问网页: {url}")
        
        # 使用会话保持 cookies
        session = requests.Session()
        session.headers.update(headers)
        
        # 添加更长的延迟
        time.sleep(3)
        
        response = session.get(url, timeout=20)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        # print(f"网页标题: {soup.title.text if soup.title else '无标题'}")
        
        # 查找比赛数据表格
        contests = []
        
        # 查找包含比赛数据的表格
        contest_tables = soup.find_all('table')
        
        for table in contest_tables:
            # 查找表格中的比赛行
            contest_rows = table.find_all('tr', attrs={'data-contestid': True})
            
            if contest_rows:
                # print(f"在表格中找到 {len(contest_rows)} 场比赛")
                
                for row in contest_rows:
                    try:
                        contest_info = parse_contest_row(row)
                        if contest_info:
                            contests.append(contest_info)
                    except Exception as e:
                        print(f"解析比赛行时出错: {e}")
                        continue
                        
                break
        
        # 如果没找到，尝试其他方法
        if not contests:
            # print("未找到 data-contestid 行，尝试其他解析方法...")
            contests = parse_alternative_method(soup)
        
        return contests
        
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 403:
            print("访问被拒绝 (403)，Codeforces 反爬虫系统生效")
            print("建议使用官方 API 或稍后重试")
        else:
            print(f"HTTP错误: {e}")
        return []
    except requests.exceptions.RequestException as e:
        print(f"网络请求错误: {e}")
        return []
    except Exception as e:
        print(f"网页爬取发生错误: {e}")
        return []

def format_codeforces_contest_time(start_timestamp, duration_seconds):
    """格式化Codeforces比赛时间范围"""
    start_time = format_codeforces_time(start_timestamp)
    end_time = calculate_codeforces_end_time(start_timestamp, duration_seconds)
    
    if start_time == 'Unknown' or end_time == 'Unknown':
        return '时间未知'
    
    return f"{start_time} 至 {end_time}"

def format_codeforces_time(timestamp):
    """格式化 Codeforces 时间戳"""
    if not timestamp:
        return "Unknown"
    
    try:
        dt = datetime.fromtimestamp(timestamp)
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    except Exception:
        return str(timestamp)

def calculate_codeforces_end_time(start_timestamp, duration_seconds):
    """计算 Codeforces 比赛结束时间"""
    if not start_timestamp or not duration_seconds:
        return "Unknown"
    
    try:
        from datetime import timedelta
        start_time = datetime.fromtimestamp(start_timestamp)
        end_time = start_time + timedelta(seconds=duration_seconds)
        return end_time.strftime('%Y-%m-%d %H:%M:%S')
    except Exception:
        return "Unknown"

def format_relative_time(relative_seconds):
    """格式化相对时间"""
    if relative_seconds is None:
        return "Unknown"
    
    try:
        if relative_seconds < 0:
            # 比赛还未开始
            days = abs(relative_seconds) // 86400
            hours = (abs(relative_seconds) % 86400) // 3600
            minutes = (abs(relative_seconds) % 3600) // 60
            
            if days > 0:
                return f"开始于 {days} 天 {hours} 小时后"
            elif hours > 0:
                return f"开始于 {hours} 小时 {minutes} 分钟后"
            else:
                return f"开始于 {minutes} 分钟后"
        else:
            # 比赛已经开始或结束
            days = relative_seconds // 86400
            hours = (relative_seconds % 86400) // 3600
            minutes = (relative_seconds % 3600) // 60
            
            if days > 0:
                return f"开始于 {days} 天 {hours} 小时前"
            elif hours > 0:
                return f"开始于 {hours} 小时 {minutes} 分钟前"
            else:
                return f"开始于 {minutes} 分钟前"
    except Exception:
        return str(relative_seconds)

def parse_contest_row(row):
    """解析单个比赛行"""
    try:
        contest_id = row.get('data-contestid')
        
        # 获取所有单元格
        cells = row.find_all(['td', 'th'])
        
        if len(cells) < 4:  # 确保有足够的列
            return None
        
        # 根据 Codeforces 的表格结构解析
        contest_info = {
            'id': contest_id,
            'name': 'Unknown',
            'writers': 'Unknown',
            'start_time': 'Unknown',
            'length': 'Unknown',
            'status': 'Unknown',
            'participants': 'Unknown'
        }
        
        # 解析比赛名称 (通常在第一列或第二列)
        for i, cell in enumerate(cells[:3]):
            link = cell.find('a')
            if link and '/contest/' in link.get('href', ''):
                contest_info['name'] = link.get_text().strip()
                break
            elif cell.get_text().strip() and not cell.get_text().strip().isdigit():
                contest_info['name'] = cell.get_text().strip()
                break
        
        # 解析其他信息 - 根据列的位置
        for i, cell in enumerate(cells):
            cell_text = cell.get_text().strip()
            
            # 跳过空单元格
            if not cell_text:
                continue
            
            # 检查是否是时间格式 (例如: "Jul/21/2025 14:35")
            if re.match(r'\w{3}/\d{2}/\d{4} \d{2}:\d{2}', cell_text):
                contest_info['start_time'] = cell_text
            
            # 检查是否是持续时间格式 (例如: "2:00", "02:00")
            elif re.match(r'\d{1,2}:\d{2}', cell_text) and len(cell_text) <= 5:
                contest_info['length'] = cell_text
            
            # 检查是否是参与者数量 (纯数字)
            elif cell_text.isdigit():
                contest_info['participants'] = cell_text
            
            # 检查状态相关的CSS类
            elif any(status in cell.get('class', []) for status in ['state', 'status']):
                contest_info['status'] = cell_text
        
        # 如果没有找到状态，根据时间推断
        if contest_info['status'] == 'Unknown':
            contest_info['status'] = determine_contest_status(contest_info['start_time'], contest_info['length'])
        
        return contest_info
        
    except Exception as e:
        print(f"解析比赛行详细错误: {e}")
        return None

def parse_alternative_method(soup):
    """备用解析方法"""
    contests = []
    
    try:
        # 查找所有可能包含比赛信息的链接
        contest_links = soup.find_all('a', href=re.compile(r'/contest/\d+'))
        
        for link in contest_links[:10]:  # 限制处理数量
            contest_id_match = re.search(r'/contest/(\d+)', link.get('href', ''))
            if contest_id_match:
                contest_id = contest_id_match.group(1)
                contest_name = link.get_text().strip()
                
                if contest_name and len(contest_name) > 3:  # 过滤掉太短的文本
                    contest_info = {
                        'id': contest_id,
                        'name': contest_name,
                        'writers': 'Unknown',
                        'start_time': 'Unknown',
                        'length': 'Unknown', 
                        'status': 'Unknown',
                        'participants': 'Unknown'
                    }
                    contests.append(contest_info)
    
    except Exception as e:
        print(f"备用解析方法错误: {e}")
    
    return contests

def determine_contest_status(start_time_str, length_str):
    """根据开始时间和持续时间判断比赛状态"""
    try:
        if start_time_str == 'Unknown' or length_str == 'Unknown':
            return 'Unknown'
        
        # 解析开始时间 (格式: "Jul/21/2025 14:35")
        start_time = datetime.strptime(start_time_str, "%b/%d/%Y %H:%M")
        
        # 解析持续时间 (格式: "2:00")
        time_parts = length_str.split(':')
        hours = int(time_parts[0])
        minutes = int(time_parts[1]) if len(time_parts) > 1 else 0
        duration_minutes = hours * 60 + minutes
        
        # 计算结束时间
        end_time = start_time + datetime.timedelta(minutes=duration_minutes)
        
        # 比较当前时间
        now = datetime.now()
        
        if now < start_time:
            return "Before"
        elif now > end_time:
            return "Finished"
        else:
            return "Running"
            
    except Exception as e:
        return "Unknown"

def display_contests(contests):
    """显示比赛信息"""
    if not contests:
        print("未找到任何即将开始的比赛信息")
        return
    
    print(f"\n找到 {len(contests)} 场 Codeforces 即将开始的比赛:")
    print("=" * 80)
    
    for i, contest in enumerate(contests, 1):
        print(f"比赛 {i}:")
        print(f"  名称: {contest['name']}")
        print(f"  比赛时间: {contest['contest_time']}")
        print(f"  状态: {contest['status']}")
        print(f"  比赛链接: {contest['contest_url']}")
        print("-" * 80)

def save_contests_to_file(contests, filename=None):
    """保存比赛信息到文件"""
    try:
        # 如果没有指定文件名，使用项目数据目录
        if filename is None:
            import os
            # 从 src/crawlers/codeforces.py 回到项目根目录，然后到 data 目录
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            data_dir = os.path.join(project_root, 'data')
            filename = os.path.join(data_dir, 'codeforces_contests.json')
        
        # 确保目录存在
        import os
        os.makedirs(os.path.dirname(filename) if os.path.dirname(filename) else '.', exist_ok=True)
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(contests, f, ensure_ascii=False, indent=2)
        # print(f"比赛信息已保存到 {filename}")
    except Exception as e:
        print(f"保存文件时出错: {e}")

if __name__ == "__main__":
    # print("Codeforces 比赛信息爬虫")
    print("=" * 50)
    
    contests = get_codeforces_contests()
    display_contests(contests)
    
    # 保存结果
    if contests:
        save_contests_to_file(contests)
    else:
        print("\n未获取到比赛信息，可能的原因:")
        print("1. Codeforces 反爬虫机制")
        print("2. 网络连接问题")
        print("3. 页面结构发生变化")
        print("4. 需要验证码验证")
        print("\n建议解决方案:")
        print("1. 稍后重试")
        print("2. 使用代理服务器")
        print("3. 降低访问频率")
        print("4. 使用 Codeforces API (如果可用)")
