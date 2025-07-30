#!/bin/bash
# 竞赛信息爬虫定时任务脚本
# 用于配置 cron 定时任务，每天晚上12点自动运行

# 获取脚本所在目录的父目录（项目根目录）
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
LOG_FILE="$PROJECT_DIR/logs/crawler.log"

# 切换到项目目录
cd "$PROJECT_DIR"

# 记录开始时间
echo "========================================" >> "$LOG_FILE"
echo "$(date '+%Y-%m-%d %H:%M:%S') - 开始运行竞赛信息爬虫" >> "$LOG_FILE"

# 运行Python脚本
python3 src/main.py >> "$LOG_FILE" 2>&1

# 记录结束时间和状态
if [ $? -eq 0 ]; then
    echo "$(date '+%Y-%m-%d %H:%M:%S') - 爬虫运行成功" >> "$LOG_FILE"
else
    echo "$(date '+%Y-%m-%d %H:%M:%S') - 爬虫运行失败" >> "$LOG_FILE"
fi

echo "========================================" >> "$LOG_FILE"

# 保持最近30天的日志（可选）
find "$SCRIPT_DIR" -name "crawler.log" -mtime +30 -delete 2>/dev/null || true
