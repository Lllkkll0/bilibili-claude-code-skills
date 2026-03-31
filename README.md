# Bilibili Search Tool

一个稳定的B站视频搜索工具，支持登录账号和多种搜索方式。

[English](./README_en.md) | 中文

## 功能特性

- 多种搜索方式：API、网页抓取、浏览器自动化
- 支持登录账号获取更多结果
- 支持Cookie配置
- 稳定的搜索体验
- 导出结果为JSON/Markdown
- 可作为Python模块导入使用

## 安装

```bash
git clone https://github.com/yourusername/bilibili-search-tool.git
cd bilibili-search-tool
pip install -r requirements.txt
```

## 快速开始

### 命令行使用

```bash
# 简单搜索
python -m bilibili_search "Python教程"

# 指定数量
python -m bilibili_search "AI" --limit 10

# 使用Cookie文件
python -m bilibili_search "Python" --cookies cookies.txt

# 保存到文件
python -m bilibili_search "Python" --output result.json
```

### Python代码使用

```python
from bilibili_search import BilibiliSearch

# 初始化搜索
search = BilibiliSearch()

# 搜索视频
results = search.search("Python教程", limit=5)

# 打印结果
for video in results:
    print(f"{video['title']} - {video['author']} - {video['play']}播放")

# 使用Cookie
search = BilibiliSearch(cookies="cookies.txt")
results = search.search("AI教程")
```

## 配置说明

### 方法1: Cookie文件

创建 `cookies.txt` 文件，格式如下：

```
# Netscape HTTP Cookie File
.bilibili.com	TRUE	/	TRUE	0	bili_jct	你的bili_jct值
.bilibili.com	TRUE	/	TRUE	0	DedeUserID	你的用户ID
```

获取Cookie方法：
1. 登录B站
2. 按F12打开开发者工具
3. Application -> Cookies -> bilibili.com
4. 复制所需Cookie值

### 方法2: 浏览器登录

```python
from bilibili_search import BilibiliSearch

search = BilibiliSearch()
# 使用已登录的浏览器会话
search.use_browser_session()
```

### 方法3: 使用第三方库

```python
# 使用bilibili-api库
from bilibili_search import BilibiliAPI

api = BilibiliAPI()
results = api.search_videos("关键词")
```

## 搜索结果格式

```json
{
  "title": "视频标题",
  "bvid": "BV号",
  "aid": "av号",
  "author": "UP主",
  "play": "播放量",
  "duration": "时长",
  "description": "简介",
  "url": "https://www.bilibili.com/video/BVxxx",
  "pubdate": "发布时间"
}
```

## 搜索方式

| 方式 | 稳定性 | 速度 | 说明 |
|------|--------|------|------|
| api | 中 | 快 | 使用B站API，需要Cookie |
| web | 低 | 中 | 抓取网页，需处理反爬 |
| browser | 高 | 慢 | 使用浏览器，最稳定 |

### 指定搜索方式

```python
# 使用API方式
results = search.search("Python", method="api")

# 使用浏览器方式
results = search.search("Python", method="browser")
```

## 项目结构

```
bilibili-search-tool/
├── bilibili_search/
│   ├── __init__.py
│   ├── core.py          # 核心搜索类
│   ├── api_client.py    # API客户端
│   ├── web_scraper.py   # 网页抓取
│   ├── browser.py       # 浏览器自动化
│   └── utils.py         # 工具函数
├── examples/
│   ├── basic_usage.py
│   └── advanced_usage.py
├── tests/
├── requirements.txt
├── setup.py
└── README.md
```

## 依赖

- requests >= 2.28
- httpx >= 0.24
- beautifulsoup4 >= 4.9
- lxml >= 4.9
- selenium (可选，用于浏览器方式)
- playwright (可选，用于浏览器方式)

## 常见问题

### Q: 搜索返回412错误
A: B站有反爬机制，建议：
   - 使用Cookie认证
   - 降低请求频率
   - 切换搜索方式

### Q: 如何获取稳定的搜索？
A:
   1. 配置有效的Cookie
   2. 使用浏览器方式
   3. 使用代理IP

### Q: 支持批量搜索吗？
A: 支持，可以使用 `search_batch()` 方法

## 开源协议

MIT License

## 贡献

欢迎提交Issue和Pull Request！

## 注意事项

- 请遵守B站的服务条款
- 不要频繁请求造成服务器压力
- 保护好你的Cookie信息