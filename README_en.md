# Bilibili Search Tool

A stable Bilibili video search tool with multiple search methods and login support.

## Features

- Multiple search methods: API, Web scraping, Browser automation
- Cookie/authentication support for better results
- Export to JSON/Markdown
- Python module support

## Installation

```bash
git clone https://github.com/yourusername/bilibili-search-tool.git
cd bilibili-search-tool
pip install -r requirements.txt
```

## Quick Start

```bash
# Simple search
python -m bilibili_search "Python tutorial"

# With limit
python -m bilibili_search "AI" --limit 10

# Using cookies
python -m bilibili_search "Python" --cookies cookies.txt
```

## Python Usage

```python
from bilibili_search import BilibiliSearch

search = BilibiliSearch()
results = search.search("Python tutorial", limit=5)

for video in results:
    print(f"{video.title} - {video.author}")
```

## Configuration

### Cookie File Format

```
# Netscape HTTP Cookie File
.bilibili.com	TRUE	/	TRUE	0	bili_jct	your_value
.bilibili.com	TRUE	/	TRUE	0	DedeUserID	your_id
```

## License

MIT