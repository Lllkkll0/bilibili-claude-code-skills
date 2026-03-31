"""
B站网页抓取客户端
"""

import re
import requests
from bs4 import BeautifulSoup
from typing import List, Dict


class BilibiliWebScraper:
    """B站网页抓取客户端"""

    def __init__(self, timeout: int = 30):
        self.session = requests.Session()
        self.timeout = timeout

        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        })

    def search(self, keyword: str, limit: int = 5) -> List[Dict]:
        """
        通过网页抓取搜索视频

        注意：B站搜索页面是JavaScript动态渲染的，
        直接抓取可能无法获取完整数据
        """
        url = f"https://search.bilibili.com/video"
        params = {
            'keyword': keyword,
            'page': 1
        }

        try:
            response = self.session.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()

            return self._parse_page(response.text, limit)

        except Exception as e:
            raise WebScraperError(f"Failed to scrape: {e}")

    def _parse_page(self, html: str, limit: int) -> List[Dict]:
        """解析搜索结果页面"""
        results = []
        soup = BeautifulSoup(html, 'lxml')

        # 尝试从多个位置提取视频信息
        video_items = soup.select('.video-item') or \
                      soup.select('.bili-video-card') or \
                      soup.select('[class*="video"]')

        for item in video_items[:limit]:
            try:
                # 尝试提取各种可能的数据属性
                title = item.select_one('[class*="title"]')
                link = item.select_one('a[href*="/video/"]')

                if title and link:
                    bvid = self._extract_bvid(link.get('href', ''))

                    results.append({
                        'title': title.get_text(strip=True),
                        'bvid': bvid,
                        'aid': '',
                        'author': self._extract_text(item, ['author', 'up']),
                        'play': self._extract_text(item, ['play', 'views']),
                        'duration': self._extract_text(item, ['duration', 'time']),
                        'description': '',
                        'url': f"https://www.bilibili.com/video/{bvid}" if bvid else '',
                        'pubdate': ''
                    })
            except Exception:
                continue

        # 如果页面解析失败，返回提示
        if not results:
            raise WebScraperError("无法从页面提取数据，可能是反爬机制")

        return results

    def _extract_bvid(self, url: str) -> str:
        """从URL提取BV号"""
        if not url:
            return ''
        # 匹配BV号
        match = re.search(r'BV[\w]+', url)
        return match.group(0) if match else ''

    def _extract_text(self, element, class_names: List[str]) -> str:
        """尝试从多个class中提取文本"""
        for cls in class_names:
            el = element.select_one(f'[class*="{cls}"]')
            if el:
                return el.get_text(strip=True)
        return ''


class WebScraperError(Exception):
    """网页抓取错误"""
    pass