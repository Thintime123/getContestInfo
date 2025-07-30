#!/bin/bash
# 自动设置比赛信息推送定时任务

echo "🕐 比赛信息推送定时任务设置工具"
echo "=================================="

# 获取脚本所在目录的绝对路径
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FULL_RUN_SCRIPT="$SCRIPT_DIR/full_run.sh"

echo "📁 项目目录: $SCRIPT_DIR"
echo "🚀 执行脚本: $FULL_RUN_SCRIPT"

# 检查脚本文件是否存在
if [ ! -f "$FULL_RUN_SCRIPT" ]; then
    echo "❌ 错误: full_run.sh 脚本不存在"
    exit 1
fi

# 确保脚本有执行权限
chmod +x "$FULL_RUN_SCRIPT"

echo ""
echo "⏰ 请选择推送时间："
echo "1) 每天早上 8:00"
echo "2) 每天中午 12:00"
echo "3) 每天下午 18:00"
echo "4) 每天晚上 20:00"
echo "5) 每天晚上 22:00"
echo "6) 每天凌晨 0:00（午夜）"
echo "7) 自定义时间"
echo "8) 查看或删除所有定时任务"
echo ""

read -p "请输入选项 (1-8): " choice

case $choice in
    1)
        CRON_TIME="0 8 * * *"
        TIME_DESC="每天早上 8:00"
        ;;
    2)
        CRON_TIME="0 12 * * *"
        TIME_DESC="每天中午 12:00"
        ;;
    3)
        CRON_TIME="0 18 * * *"
        TIME_DESC="每天下午 18:00"
        ;;
    4)
        CRON_TIME="0 20 * * *"
        TIME_DESC="每天晚上 20:00"
        ;;
    5)
        CRON_TIME="0 22 * * *"
        TIME_DESC="每天晚上 22:00"
        ;;
    6)
        CRON_TIME="0 0 * * *"
        TIME_DESC="每天凌晨 0:00（午夜）"
        ;;
    7)
        echo ""
        echo "📝 自定义时间格式说明："
        echo "  格式: 分钟 小时 日 月 星期"
        echo "  例如: 30 14 * * * 表示每天 14:30"
        echo "  例如: 0 9 * * 1-5 表示工作日早上 9:00"
        echo ""
        read -p "请输入 cron 时间表达式: " CRON_TIME
        read -p "请输入时间描述: " TIME_DESC
        ;;
    8)
        echo ""
        echo "📅 当前定时任务列表："
        crontab -l
        echo ""
        read -p "是否删除所有定时任务？(y/N): " delete_confirm
        if [[ $delete_confirm =~ ^[Yy]$ ]]; then
            crontab -r
            echo "✅ 所有定时任务已删除"
        fi
        exit 0
        ;;
    *)
        echo "❌ 无效选项"
        exit 1
        ;;
esac

echo ""
echo "📋 定时任务配置："
echo "  时间: $TIME_DESC"
echo "  表达式: $CRON_TIME"
echo "  脚本: $FULL_RUN_SCRIPT"
echo ""

read -p "确认添加此定时任务？(y/N): " confirm

if [[ $confirm =~ ^[Yy]$ ]]; then
    # 获取当前 crontab
    crontab -l 2>/dev/null > /tmp/current_cron || true
    
    # 添加新的定时任务
    echo "# 比赛信息自动推送 - $TIME_DESC" >> /tmp/current_cron
    echo "$CRON_TIME $FULL_RUN_SCRIPT" >> /tmp/current_cron
    
    # 安装新的 crontab
    crontab /tmp/current_cron
    
    if [ $? -eq 0 ]; then
        echo "✅ 定时任务设置成功！"
        echo ""
        echo "📅 当前定时任务列表："
        crontab -l
        echo ""
        echo "🎯 下次推送时间: $TIME_DESC"
        echo "📝 查看日志: tail -f $SCRIPT_DIR/../logs/full_crawler.log"
        echo "❌ 删除定时任务: crontab -e"
    else
        echo "❌ 设置定时任务失败"
        exit 1
    fi
    
    # 清理临时文件
    rm -f /tmp/current_cron
else
    echo "⭕ 已取消设置"
fi
