# 微信读书神来之笔收集器 (weread-highlights)

定时拉取微信读书的划线笔记, AI筛选出「金句级」标注, 自动生成精美阅读卡片图。

## 功能特性

- **微信读书笔记拉取**: 通过API获取用户的书籍列表和划线笔记
- **AI金句筛选**: 多维度评分(文采、启发性、共鸣感、传播性)
- **精美卡片生成**: 多种风格(简约白、深色系、暖色调等)
- **每日一推**: 每天自动选一条最佳金句生成卡片
- **年度合集**: 年底自动生成年度阅读精华PDF

## 安装

```bash
pip install weread-highlights
```

或从源码安装:

```bash
git clone https://github.com/52pojie01/weread-highlights.git
cd weread-highlights
pip install -e .
```

## 使用方法

### 1. 获取微信读书Cookie

登录 [微信读书网页版](https://weread.qq.com/), 从浏览器开发者工具中复制Cookie。

### 2. 拉取划线笔记

```bash
weread collect --cookie "your_cookie_here" --threshold 6.0
```

### 3. 生成金句卡片

```bash
weread card --text "人生如逆旅, 我亦是行人" --title "苏轼词选" --author "苏轼" --style dark
```

### 4. 每日一推

```bash
weread daily --style warm
```

### 5. 年度报告

```bash
weread annual --year 2024 --style classic_green
```

### 6. 查看统计

```bash
weread stats
```

### 7. 列出可用风格

```bash
weread list-styles
```

## 卡片风格

| 风格 | 英文名 | 描述 |
|------|--------|------|
| 简约白 | minimal_white | 清新淡雅 |
| 深色系 | dark | 沉稳内敛 |
| 暖色调 | warm | 温馨治愈 |
| 墨绿书卷 | classic_green | 古典雅致 |
| 暮色蓝 | twilight_blue | 文艺深邃 |

## 开发

```bash
# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
python -m pytest tests/ -v
```

## License

MIT License
