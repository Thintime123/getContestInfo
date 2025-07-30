# 🏆 竞赛信息爬虫与自动推送系统

一个自动化的编程竞赛信息收集与微信推送系统，支持多个主流竞赛平台的比赛信息爬取，并可通过多种方式自动推送到微信。

## 📋 功能特性

- 🕷️ **多平台爬虫**：支持洛谷、Codeforces、HDU OJ、AtCoder、牛客网
- 📱 **多种推送方式**：支持Server酱个人推送、企业微信群推送、钉钉、飞书
- ⏰ **自动化调度**：支持cron定时任务，每日自动推送
- � **智能筛选**：可配置推送最近N天的比赛或所有比赛信息
- �📊 **数据统一**：所有平台数据格式统一，便于处理
- 📝 **详细日志**：完整的运行日志记录

## � 项目结构

```
getContestInfo/
├── README.md                    # 项目说明文档
├── .gitignore                  # Git忽略文件
├── src/                        # Python源码目录
│   ├── __init__.py
│   ├── main.py                 # 🎯 主程序入口
│   ├── crawlers/               # 爬虫模块
│   │   ├── __init__.py
│   │   ├── atcoder.py          # AtCoder爬虫
│   │   ├── codeforces.py       # Codeforces爬虫
│   │   ├── hdu.py              # HDU OJ爬虫
│   │   ├── luogu.py            # 洛谷爬虫
│   │   └── nowcoder.py         # 牛客网爬虫
│   ├── utils/                  # 工具模块
│   │   ├── __init__.py
│   │   ├── logger.py           # 日志工具
│   │   └── config.py           # 配置管理
│   └── notification/           # 通知模块
│       ├── __init__.py
│       ├── wechat_push.py      # 企业微信群推送
│       └── wechat_personal_push.py  # 个人推送（Server酱等）
├── scripts/                    # Shell脚本目录
│   ├── run_crawler.sh          # 爬虫运行脚本
│   ├── full_run.sh             # 完整流程脚本（爬虫+推送）
│   └── setup_cron.sh           # Cron定时任务设置脚本
├── config/                     # 配置文件目录
│   ├── wechat_config.json      # 企业微信群配置
│   └── wechat_personal_config.json  # 个人推送配置
├── data/                       # 数据文件目录
│   ├── contests_data.json      # 汇总的比赛数据
│   ├── crawler_status.json     # 爬虫状态信息
│   ├── wechat_message.txt      # 生成的微信消息
│   ├── atcoder_contests.json   # AtCoder比赛数据
│   ├── codeforces_contests.json # Codeforces比赛数据
│   ├── hdu_contests.json       # HDU比赛数据
│   ├── luogu_contests.json     # 洛谷比赛数据
│   └── nowcoder_contests.json  # 牛客比赛数据（如果生成）
└── logs/                       # 日志文件目录
    ├── crawler.log             # 爬虫运行日志
    ├── full_crawler.log        # 完整流程日志
    └── wechat_personal_send_log.json  # 个人推送日志
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install requests beautifulsoup4 lxml
```

### 2. 运行爬虫

```bash
# 从项目根目录运行
python src/main.py
```

### 3. 配置推送（可选）

#### 使用推送配置管理工具（推荐）
```bash
# 运行推送配置管理器
python src/utils/push_manager.py
# 选择推送方式：
# 1. 仅个人微信推送（默认）
# 2. 仅企业微信群推送  
# 3. 两者都推送
# 4. 禁用所有推送
```

#### 手动配置Server酱个人推送
```bash
# 运行个人推送配置
python src/notification/wechat_personal_push.py
# 根据提示编辑 config/wechat_personal_config.json
```

#### 手动配置企业微信群推送
```bash
# 运行企业微信推送（会自动创建配置文件）
python src/notification/wechat_push.py
# 编辑 config/wechat_config.json 填入正确的 webhook_url
```

## �📂 脚本文件说明

### 🐍 Python 脚本

#### 核心爬虫脚本
- **`src/main.py`** - 🎯 **主程序**
  - 统一调度所有平台爬虫
  - 收集并整合比赛信息
  - 生成微信推送消息内容
  - 保存数据到JSON文件

#### 平台爬虫脚本
- **`src/crawlers/luogu.py`** - 🟣 **洛谷爬虫**
  - 爬取洛谷平台比赛信息
  - 解析JavaScript变量获取数据
  - 处理URL编码和时间格式

- **`src/crawlers/codeforces.py`** - 🔵 **Codeforces爬虫**
  - 使用官方API获取比赛信息
  - 过滤未开始的比赛
  - 处理时间戳转换

- **`hdu.py`** - 🟠 **HDU OJ爬虫**
  - 解析HDU在线评测系统比赛页面
  - 处理多种中文编码（GBK、GB2312等）
  - 提取比赛状态和时间信息

- **`atcoder.py`** - 🟢 **AtCoder爬虫**
  - 爬取AtCoder比赛页面
  - 解析比赛时间和状态
  - 计算比赛剩余时间

- **`nowcoder.py`** - 🔴 **牛客网爬虫**
  - 爬取牛客网竞赛信息
  - 解析HTML结构获取比赛数据
  - 处理比赛状态判断

#### 推送相关脚本
- **`wechat_personal_push.py`** - 📱 **个人微信推送**
  - 支持Server酱、钉钉、飞书多种推送方式
  - 配置文件驱动的推送系统
  - 推送日志记录功能

- **`wechat_push.py`** - 🏢 **企业微信推送**
  - 企业微信群机器人推送
  - Webhook方式发送消息
  - 错误处理和日志记录

#### 配置和测试脚本
- **`setup_serverchan.py`** - ⚙️ **Server酱配置向导**
  - 交互式配置Server酱推送
  - 自动打开官网获取SendKey
  - 配置验证和测试功能

- **`test_wechat.py`** - 🧪 **微信推送测试**
  - 测试微信推送功能是否正常
  - 验证配置文件有效性
  - 快速诊断推送问题

- **`debug_luogu.py`** - 🔧 **洛谷调试脚本**
  - 洛谷爬虫调试工具
  - 分析页面结构变化
  - 调试JavaScript解析逻辑

### 🚀 Shell 脚本

- **`full_run.sh`** - 🔄 **完整流程执行脚本**
  - 自动执行爬虫收集 → 微信推送的完整流程
  - 详细的日志记录和错误处理
  - 用于cron定时任务调度

- **`setup_cron.sh`** - ⏰ **定时任务配置脚本**
  - 交互式配置cron定时任务
  - 支持多种预设时间选择
  - 自定义时间配置功能
  - 自动验证和安装定时任务

- **`run_crawler.sh`** - 🕷️ **爬虫快速运行脚本**
  - 快速运行所有爬虫
  - 简化的执行流程
  - 基础的状态输出

## 📄 配置文件说明

### 推送配置
- **`wechat_personal_config.json`** - 个人微信推送配置（Server酱、钉钉、飞书）
- **`wechat_config.json`** - 企业微信群推送配置

### 数据文件
- **`contests_data.json`** - 所有平台比赛数据汇总
- **`wechat_message.txt`** - 生成的微信推送消息内容
- **`crawler_status.json`** - 爬虫运行状态记录

### 平台数据文件
- **`luogu_contests.json`** - 洛谷比赛数据
- **`codeforces_contests.json`** - Codeforces比赛数据
- **`hdu_contests.json`** - HDU OJ比赛数据
- **`atcoder_contests.json`** - AtCoder比赛数据

### 日志文件
- **`crawler.log`** - 爬虫运行日志
- **`full_crawler.log`** - 完整流程运行日志
- **`wechat_send_log.json`** - 微信推送日志
- **`wechat_personal_send_log.json`** - 个人推送日志

## 🚀 快速开始

### 1. 环境准备
```bash
# 安装依赖
pip install requests beautifulsoup4

# 给脚本添加执行权限
chmod +x *.sh
```

### 2. 配置推送方式

#### Server酱个人推送（推荐）
```bash
# 运行配置向导
python3 setup_serverchan.py
```

#### 企业微信群推送
```bash
# 编辑企业微信配置
nano wechat_config.json
```

### 3. 测试运行
```bash
# 测试爬虫功能
python3 main.py

# 测试推送功能
python3 wechat_personal_push.py

# 测试完整流程
./full_run.sh
```

### 4. 设置定时任务
```bash
# 运行定时任务配置向导
./setup_cron.sh
```

## 📖 使用说明

### 手动运行
```bash
# 收集比赛信息
python3 main.py

# 推送到个人微信
python3 wechat_personal_push.py

# 推送到企业微信群
python3 wechat_push.py

# 完整流程
./full_run.sh
```

### 查看运行状态
```bash
# 查看定时任务
crontab -l

# 查看运行日志
tail -f full_crawler.log

# 查看最新比赛信息
cat contests_data.json | jq '.'
```

### 管理定时任务
```bash
# 编辑定时任务
crontab -e

# 删除所有定时任务
crontab -r

# 重新配置定时任务
./setup_cron.sh
```

## 🛠️ 推送方式配置

### Server酱（个人微信）
1. 访问 https://sct.ftqq.com/
2. 微信扫码登录
3. 获取SendKey
4. 运行 `python3 setup_serverchan.py` 配置

### 企业微信群
1. 在企业微信群中添加群机器人
2. 复制Webhook地址
3. 编辑 `wechat_config.json` 配置文件

### 钉钉群
1. 在钉钉群中添加自定义机器人
2. 设置关键词为"比赛"
3. 在 `wechat_personal_config.json` 中配置

### 飞书群
1. 在飞书群中添加自定义机器人
2. 复制Webhook地址
3. 在 `wechat_personal_config.json` 中配置

## ⚠️ 注意事项

1. **网络要求**：需要稳定的网络连接访问各竞赛平台
2. **编码处理**：自动处理中文网站的编码问题
3. **时区处理**：自动处理不同平台的时区差异
4. **频率限制**：建议设置合理的爬取频率，避免过度请求
5. **错误处理**：脚本包含完善的错误处理和重试机制

## 📞 故障排除

### 爬虫问题
- 检查网络连接
- 查看 `crawler.log` 日志
- 验证平台网站是否可访问

### 推送问题
- 确认配置文件格式正确
- 检查SendKey或Webhook有效性
- 查看推送日志文件

### 定时任务问题
- 检查cron服务是否运行：`systemctl status cron`
- 确认脚本路径正确
- 查看系统日志：`journalctl -u cron`

## 📊 系统架构

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   平台爬虫      │ -> │   数据整合      │ -> │   消息推送      │
│                 │    │                 │    │                 │
│ • luogu.py      │    │ • main.py       │    │ • Server酱      │
│ • codeforces.py │    │ • 格式统一      │    │ • 企业微信      │
│ • hdu.py        │    │ • JSON存储      │    │ • 钉钉/飞书     │
│ • atcoder.py    │    │                 │    │                 │
│ • nowcoder.py   │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         v                       v                       v
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   平台数据      │    │   汇总数据      │    │   推送日志      │
│                 │    │                 │    │                 │
│ • *.json        │    │ • contests_data │    │ • send_log.json │
│                 │    │ • message.txt   │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🎯 开发计划

- [ ] 添加更多竞赛平台支持
- [ ] 实现Web界面管理
- [ ] 添加比赛提醒功能
- [ ] 支持个性化推送配置
- [ ] 添加数据分析功能

---

**作者**：thin-time  
**创建时间**：2025年7月22日  
**最后更新**：2025年7月22日
