#!/bin/bash
# 快速配置比赛筛选选项的脚本

echo "🔧 快速比赛筛选配置"
echo "========================================"

# 获取脚本所在目录的父目录（项目根目录）
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "📁 项目目录: $PROJECT_DIR"
echo ""

echo "请选择筛选模式："
echo "1) 推送最近3天的比赛 (推荐)"
echo "2) 推送最近7天的比赛"
echo "3) 推送所有爬取到的比赛"
echo "4) 使用配置管理工具 (高级选项)"
echo ""

read -p "请输入选项 (1-4): " choice

case $choice in
    1)
        echo "✅ 设置为推送最近3天的比赛..."
        python3 -c "
import json
import sys
import os
sys.path.append('$PROJECT_DIR/src')

config_file = '$PROJECT_DIR/config/push_config.json'
try:
    with open(config_file, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    config.setdefault('contest_filter', {})['filter_by_days'] = True
    config['contest_filter']['days_range'] = 3
    
    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    
    print('📅 已设置为推送最近3天内的比赛')
    print('💾 配置已保存成功！')
except Exception as e:
    print(f'❌ 配置失败: {e}')
    sys.exit(1)
"
        ;;
    2)
        echo "✅ 设置为推送最近7天的比赛..."
        python3 -c "
import json
import sys
import os
sys.path.append('$PROJECT_DIR/src')

config_file = '$PROJECT_DIR/config/push_config.json'
try:
    with open(config_file, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    config.setdefault('contest_filter', {})['filter_by_days'] = True
    config['contest_filter']['days_range'] = 7
    
    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    
    print('📅 已设置为推送最近7天内的比赛')
    print('💾 配置已保存成功！')
except Exception as e:
    print(f'❌ 配置失败: {e}')
    sys.exit(1)
"
        ;;
    3)
        echo "✅ 设置为推送所有比赛信息..."
        python3 -c "
import json
import sys
import os
sys.path.append('$PROJECT_DIR/src')

config_file = '$PROJECT_DIR/config/push_config.json'
try:
    with open(config_file, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    config.setdefault('contest_filter', {})['filter_by_days'] = False
    
    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    
    print('📅 已设置为推送所有比赛信息')
    print('💾 配置已保存成功！')
except Exception as e:
    print(f'❌ 配置失败: {e}')
    sys.exit(1)
"
        ;;
    4)
        echo "🚀 启动配置管理工具..."
        cd "$PROJECT_DIR"
        python3 src/utils/contest_config_manager.py
        ;;
    *)
        echo "❌ 无效选项"
        exit 1
        ;;
esac

if [ $choice -ne 4 ]; then
    echo ""
    echo "🎯 下次运行爬虫时新配置将生效"
    echo "📝 你也可以直接编辑 config/push_config.json 文件"
    echo "🚀 运行爬虫: python3 src/main.py"
    echo "🔧 高级配置: python3 src/utils/contest_config_manager.py"
fi
