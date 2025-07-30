import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import json
import re

def get_nowcoder_contests():
    """获取牛客网比赛信息"""
    url = 'https://ac.nowcoder.com/acm/contest/vip-index'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Referer': 'https://www.nowcoder.com/',
        'Connection': 'keep-alive',
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        contests = []
        
        # 根据HTML结构查找比赛项目
        contest_items = soup.find_all('div', class_='platform-item js-item')
        
        # print(f"找到 {len(contest_items)} 个比赛项目")
        
        for item in contest_items:
            contest_info = parse_nowcoder_contest(item)
            if contest_info and is_future_contest(contest_info['contest_time']):
                contests.append(contest_info)
        
        # 按时间排序
        contests = sort_contests_by_time(contests)
        return contests
        
    except requests.exceptions.RequestException as e:
        print(f"网络请求错误: {e}")
        return []
    except Exception as e:
        print(f"发生错误: {e}")
        return []

def parse_nowcoder_contest(item):
    """解析单个牛客比赛项目"""
    try:
        contest_info = {
            'name': 'Unknown',
            'contest_time': 'Unknown',
            'status': 'Unknown',
            'contest_url': 'Unknown'
        }
        
        # 查找比赛名称和链接 - 在 platform-item-main 中的 h4 标签
        main_div = item.find('div', class_='platform-item-main')
        if main_div:
            title_element = main_div.find('h4')
            if title_element:
                link_element = title_element.find('a')
                if link_element:
                    contest_info['name'] = link_element.text.strip()
                    href = link_element.get('href', '')
                    if href.startswith('/'):
                        contest_info['contest_url'] = f"https://ac.nowcoder.com{href}"
                    else:
                        contest_info['contest_url'] = href
        
        # 查找比赛时间信息 - 在 platform-info 的 ul 中
        info_div = item.find('ul', class_='platform-info')
        if info_div:
            time_li = info_div.find('li', class_='time-icon')
            if time_li:
                # 提取时间文本，格式如: "报名时间： 2025-05-08 10:00 至 2025-07-22 17:00"
                time_text = time_li.get_text(strip=True)
                # 查找比赛时间（不是报名时间）
                if '比赛时间' in time_text or 'match-time-icon' in str(time_li.get('class', [])):
                    contest_info['contest_time'] = extract_contest_time(time_text)
            
            # 如果没找到比赛时间，尝试其他li元素
            if contest_info['contest_time'] == 'Unknown':
                all_lis = info_div.find_all('li')
                for li in all_lis:
                    text = li.get_text(strip=True)
                    if '比赛时间' in text or 'match-time-icon' in str(li.get('class', [])):
                        contest_info['contest_time'] = extract_contest_time(text)
                        break
        
        # 查找状态信息 - 多个位置尝试
        # 1. 首先尝试按钮状态
        btn_element = item.find('a', class_='btn btn-default')
        if btn_element:
            contest_info['status'] = btn_element.text.strip()
        
        # 2. 如果按钮没有状态，尝试倒计时信息
        if contest_info['status'] == 'Unknown':
            countdown_element = item.find('div', class_='platform-countdown')
            if countdown_element:
                countdown_text = countdown_element.text.strip()
                if '距比赛' in countdown_text:
                    contest_info['status'] = '即将开始'
                elif '已结束' in countdown_text:
                    contest_info['status'] = '已结束'
                else:
                    contest_info['status'] = countdown_text
        
        # 3. 尝试查找其他状态指示器
        if contest_info['status'] == 'Unknown':
            # 查找图标状态
            icon_element = item.find('i', class_='icon-nc-member')
            if icon_element:
                status_title = icon_element.get('data-title', '')
                if status_title:
                    contest_info['status'] = status_title
            
            # 查找其他可能的状态元素
            if contest_info['status'] == 'Unknown':
                status_elements = item.find_all(['span', 'div'], class_=lambda x: x and ('status' in x or 'state' in x))
                for elem in status_elements:
                    status_text = elem.text.strip()
                    if status_text and len(status_text) < 20:  # 避免长文本
                        contest_info['status'] = status_text
                        break
        
        return contest_info
        
    except Exception as e:
        print(f"解析单个比赛项目时出错: {e}")
        return None

def extract_contest_time(time_text):
    """从时间文本中提取比赛时间范围"""
    try:
        # 移除多余的空白字符
        time_text = ' '.join(time_text.split())
        
        # 查找时间模式，如 "2025-07-22 12:00 至 2025-07-22 17:00"
        import re
        time_pattern = r'(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2})\s*至\s*(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2})'
        match = re.search(time_pattern, time_text)
        
        if match:
            start_time = match.group(1)
            end_time = match.group(2)
            return f"{start_time} 至 {end_time}"
        
        # 如果没有找到完整的时间范围，返回原始文本
        return time_text
        
    except Exception as e:
        print(f"提取时间信息失败: {e}")
        return time_text

def parse_nowcoder_time(time_text):
    """解析牛客网时间格式"""
    try:
        # 常见格式: "2024-01-15 14:00"
        time_text = ' '.join(time_text.split())
        return datetime.strptime(time_text, '%Y-%m-%d %H:%M')
    except:
        try:
            # 其他可能的格式
            return datetime.strptime(time_text, '%Y/%m/%d %H:%M')
        except:
            return None

def is_future_contest(contest_time_str):
    """判断比赛是否在未来或正在进行"""
    if contest_time_str == 'Unknown':
        return False
    try:
        # 从比赛时间字符串中提取开始时间
        import re
        time_pattern = r'(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2})'
        match = re.search(time_pattern, contest_time_str)
        
        if match:
            start_time_str = match.group(1)
            start_time = datetime.strptime(start_time_str, '%Y-%m-%d %H:%M')
            now = datetime.now()
            # 返回未来或正在进行的比赛（允许2小时的缓冲时间）
            return start_time > now - timedelta(hours=2)
        
        return False
    except:
        return False

def sort_contests_by_time(contests):
    """按开始时间排序比赛"""
    try:
        def get_start_time(contest):
            contest_time = contest['contest_time']
            if contest_time == 'Unknown':
                return datetime.min
            
            import re
            time_pattern = r'(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2})'
            match = re.search(time_pattern, contest_time)
            
            if match:
                start_time_str = match.group(1)
                return datetime.strptime(start_time_str, '%Y-%m-%d %H:%M')
            
            return datetime.min
        
        return sorted(contests, key=get_start_time)
    except:
        return contests

def display_nowcoder_contests(contests):
    """显示牛客网比赛信息"""
    if not contests:
        print("未找到任何正在进行或即将开始的比赛信息")
        return
    
    print(f"\n找到 {len(contests)} 场正在进行或即将开始的 nowcoder 比赛:")
    print("=" * 80)
    
    for i, contest in enumerate(contests, 1):
        print(f"比赛 {i}:")
        print(f"  名称: {contest['name']}")
        print(f"  比赛时间: {contest['contest_time']}")
        print(f"  状态: {contest['status']}")
        print(f"  比赛链接: {contest['contest_url']}")
        print("-" * 80)

if __name__ == "__main__":
    contests = get_nowcoder_contests()
    display_nowcoder_contests(contests)

