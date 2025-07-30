import requests
from bs4 import BeautifulSoup
import time
import json
import re
from datetime import datetime

def get_hdu_contests():
    """获取 HDU 比赛信息"""
    
    url = 'https://acm.hdu.edu.cn/contests/contest_list.php'
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    }
    
    try:
        # print(f"正在访问: {url}")
        
        # 添加延迟避免被限制
        time.sleep(2)
        
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        # 尝试不同的编码方式
        encodings = ['gbk', 'gb2312', 'gb18030', 'utf-8']
        soup = None
        
        for encoding in encodings:
            try:
                response.encoding = encoding
                soup = BeautifulSoup(response.text, 'html.parser')
                # 检测中文字符是否正常显示
                test_text = soup.get_text()[:500]  # 取前500个字符测试
                if '中国' in test_text or '比赛' in test_text or not any(ord(c) > 127 and '?' in c for c in test_text[:100]):
                    # print(f"使用编码: {encoding}")
                    break
            except Exception:
                continue
        
        if not soup:
            # 如果所有编码都失败，使用默认的 utf-8
            response.encoding = 'utf-8'
            soup = BeautifulSoup(response.text, 'html.parser')
        # print(f"页面标题: {soup.title.text if soup.title else '无标题'}")
        
        # 查找比赛数据表格 - 根据您提供的HTML结构
        contests = []
        
        # 查找包含比赛数据的表格
        table = soup.find('table', {'width': '100%', 'border': '0', 'align': 'center', 'cellspacing': '2', 'class': 'table_text'})
        
        if not table:
            print("未找到比赛表格，尝试其他选择器...")
            # 备用方案：查找包含比赛信息的表格
            tables = soup.find_all('table')
            for t in tables:
                if t.find('td', string=lambda text: text and 'Contest Name' in text):
                    table = t
                    break
        
        if table:
            # print("找到比赛表格")
            
            # 查找所有表格行
            rows = table.find_all('tr')
            
            # 跳过表头，处理比赛行
            for row in rows[1:]:  # 跳过表头
                try:
                    contest_info = parse_hdu_contest_row(row)
                    if contest_info:
                        # 只保留正在进行或即将开始的比赛
                        status = contest_info.get('status', '').lower()
                        if any(keyword in status for keyword in ['pending', 'private', 'running', '即将开始', '进行中']):
                            contests.append(contest_info)
                            # print(f"添加比赛: {contest_info['name']} (状态: {contest_info['status']})")
                        elif contest_info.get('start_time') != 'Unknown':
                            # 如果有具体时间，判断是否是未来的比赛
                            if is_future_contest(contest_info.get('start_time')):
                                contests.append(contest_info)
                                print(f"添加未来比赛: {contest_info['name']}")
                except Exception as e:
                    print(f"解析比赛行时出错: {e}")
                    continue
        else:
            print("未找到比赛表格")
            return []
        
        # 按开始时间排序
        contests = sort_contests_by_time(contests)
        
        # print(f"筛选出 {len(contests)} 场正在进行或即将开始的比赛")
        return contests
        
    except requests.exceptions.RequestException as e:
        print(f"网络请求错误: {e}")
        return []
    except Exception as e:
        print(f"发生错误: {e}")
        return []

def parse_hdu_contest_row(row):
    """解析单个 HDU 比赛行"""
    try:
        cells = row.find_all('td')
        
        if len(cells) < 5:  # 确保有足够的列
            return None
        
        contest_info = {
            'id': 'Unknown',
            'name': 'Unknown',
            'start_time': 'Unknown',
            'type': 'Unknown',
            'status': 'Unknown',
            'register_url': 'Unknown'
        }
        
        # 根据 HDU 的表格结构解析
        for i, cell in enumerate(cells):
            cell_text = cell.get_text().strip()
            
            if i == 0:  # 第一列通常是序号，跳过
                continue
            elif i == 1:  # 第二列是比赛名称和链接
                # 查找比赛链接
                link = cell.find('a')
                if link:
                    contest_info['name'] = link.get_text().strip()
                    href = link.get('href', '')
                    # 提取比赛ID
                    id_match = re.search(r'cid=(\d+)', href)
                    if id_match:
                        contest_info['id'] = id_match.group(1)
                    contest_info['contest_url'] = f"https://acm.hdu.edu.cn{href}" if href.startswith('/') else href
                else:
                    contest_info['name'] = cell_text
                    
            elif i == 2:  # 第三列是开始时间
                contest_info['start_time'] = cell_text
                
            elif i == 3:  # 第四列是类型
                contest_info['type'] = cell_text
                
            elif i == 4:  # 第五列是状态
                contest_info['status'] = cell_text
                
            elif i == 5:  # 第六列可能是注册链接
                register_link = cell.find('a')
                if register_link:
                    href = register_link.get('href', '')
                    contest_info['register_url'] = f"https://acm.hdu.edu.cn{href}" if href.startswith('/') else href
        
        # 只返回有效的比赛信息
        if contest_info['name'] != 'Unknown' and contest_info['name']:
            return contest_info
        else:
            return None
            
    except Exception as e:
        print(f"解析比赛行详细错误: {e}")
        return None

def is_future_contest(start_time_str):
    """判断比赛是否是未来的比赛"""
    if start_time_str == 'Unknown' or not start_time_str:
        return False
    
    try:
        # 尝试解析不同的时间格式
        time_formats = [
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%d %H:%M',
            '%Y/%m/%d %H:%M:%S',
            '%Y/%m/%d %H:%M',
            '%m/%d/%Y %H:%M',
            '%d/%m/%Y %H:%M'
        ]
        
        contest_time = None
        for fmt in time_formats:
            try:
                contest_time = datetime.strptime(start_time_str, fmt)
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

def sort_contests_by_time(contests):
    """按开始时间排序比赛"""
    def get_sort_key(contest):
        start_time_str = contest.get('start_time', '')
        if start_time_str == 'Unknown' or not start_time_str:
            return datetime.max  # 未知时间放在最后
        
        try:
            # 尝试解析时间
            time_formats = [
                '%Y-%m-%d %H:%M:%S',
                '%Y-%m-%d %H:%M',
                '%Y/%m/%d %H:%M:%S',
                '%Y/%m/%d %H:%M',
                '%m/%d/%Y %H:%M',
                '%d/%m/%Y %H:%M'
            ]
            
            for fmt in time_formats:
                try:
                    return datetime.strptime(start_time_str, fmt)
                except ValueError:
                    continue
            
            return datetime.max
        except Exception:
            return datetime.max
    
    try:
        return sorted(contests, key=get_sort_key)
    except Exception:
        return contests

def display_hdu_contests(contests):
    """显示 HDU 比赛信息"""
    if not contests:
        print("未找到任何正在进行或即将开始的比赛信息")
        return
    
    print(f"\n找到 {len(contests)} 场 hdu 正在进行或即将开始的比赛:")
    print("=" * 80)
    
    for i, contest in enumerate(contests, 1):
        print(f"比赛 {i}:")
        # print(f"  ID: {contest['id']}")
        print(f"  名称: {contest['name']}")
        print(f"  开始时间: {contest['start_time']}")
        print(f"  类型: {contest['type']}")
        print(f"  状态: {contest['status']}")
        
        if contest.get('contest_url') and contest['contest_url'] != 'Unknown':
            print(f"  比赛链接: {contest['contest_url']}")
        
        if contest.get('register_url') and contest['register_url'] != 'Unknown':
            print(f"  注册链接: {contest['register_url']}")
        
        print("-" * 80)

def save_hdu_contests_to_file(contests, filename=None):
    """保存 HDU 比赛信息到文件"""
    try:
        # 如果没有指定文件名，使用项目数据目录
        if filename is None:
            import os
            # 从 src/crawlers/hdu.py 回到项目根目录，然后到 data 目录
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            data_dir = os.path.join(project_root, 'data')
            filename = os.path.join(data_dir, 'hdu_contests.json')
            
        # 确保目录存在
        import os
        os.makedirs(os.path.dirname(filename) if os.path.dirname(filename) else '.', exist_ok=True)
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(contests, f, ensure_ascii=False, indent=2)
        # print(f"比赛信息已保存到 {filename}")
    except Exception as e:
        print(f"保存文件时出错: {e}")

if __name__ == "__main__":
    # print("HDU OJ 比赛信息爬虫")
    # print("=" * 50)
    
    contests = get_hdu_contests()
    display_hdu_contests(contests)
    
    # 保存结果
    if contests:
        save_hdu_contests_to_file(contests)
    else:
        print("\n未获取到比赛信息，可能的原因:")
        print("1. 网络连接问题")
        print("2. HDU 网站结构发生变化")
        print("3. 当前没有正在进行或即将开始的比赛")
        print("4. 访问被限制")
