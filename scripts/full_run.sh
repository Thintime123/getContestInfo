#!/bin/bash
# 完整的竞赛信息爬虫+微信推送脚本
# 用于 cron 定时任务：爬取比赛信息并自动推送到微信群

# 获取脚本所在目录的父目录（项目根目录）
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
LOG_FILE="$PROJECT_DIR/logs/full_crawler.log"

# 切换到项目目录
cd "$PROJECT_DIR"

# 记录开始时间
echo "========================================" >> "$LOG_FILE"
echo "$(date '+%Y-%m-%d %H:%M:%S') - 开始运行完整流程" >> "$LOG_FILE"

# 第一步：运行爬虫收集比赛信息
echo "$(date '+%Y-%m-%d %H:%M:%S') - 步骤1: 爬取比赛信息" >> "$LOG_FILE"
python3 src/main.py >> "$LOG_FILE" 2>&1
crawler_status=$?

if [ $crawler_status -eq 0 ]; then
    echo "$(date '+%Y-%m-%d %H:%M:%S') - 爬虫运行成功" >> "$LOG_FILE"
    
    # 第二步：智能推送（根据配置决定推送方式）
    echo "$(date '+%Y-%m-%d %H:%M:%S') - 步骤2: 开始智能推送" >> "$LOG_FILE"
    python3 src/notification/smart_push.py >> "$LOG_FILE" 2>&1
    push_status=$?
    
    if [ $push_status -eq 0 ]; then
        echo "$(date '+%Y-%m-%d %H:%M:%S') - 推送成功" >> "$LOG_FILE"
        final_status="全部成功"
    else
        echo "$(date '+%Y-%m-%d %H:%M:%S') - 推送失败或部分失败" >> "$LOG_FILE"
        final_status="爬虫成功，推送失败"
    fi
else
    echo "$(date '+%Y-%m-%d %H:%M:%S') - 爬虫运行失败" >> "$LOG_FILE"
    final_status="爬虫失败"
fi

echo "$(date '+%Y-%m-%d %H:%M:%S') - 完整流程结束: $final_status" >> "$LOG_FILE"
echo "========================================" >> "$LOG_FILE"

# 清理旧日志（保留最近30天）
find "$SCRIPT_DIR" -name "full_crawler.log" -mtime +30 -delete 2>/dev/null || true
