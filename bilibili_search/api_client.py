"""
B站API客户端
"""

import json
import requests
from typing import List, Dict, Optional


class BilibiliAPIClient:
    """B站API搜索客户端"""

    def __init__(self, cookies: Optional[Dict] = None, timeout: int = 30):
        self.session = requests.Session()
        self.timeout = timeout

        # 设置请求头
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Referer': 'https://www.bilibili.com',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        })

        # 设置Cookie
        if cookies:
            self.session.cookies.update(cookies)

        # 搜索API
        self.search_url = "https://api.bilibili.com/x/web-interface/search/type"

    def search(self, keyword: str, limit: int = 5) -> List[Dict]:
        """
        通过API搜索视频

        Args:
            keyword: 搜索关键词
            limit: 结果数量

        Returns:
            视频信息列表
        """
        params = {
            'search_type': 'video',
            'keyword': keyword,
            'page': 1,
            'page_size': min(limit, 20),
            'platform': 'pc'
        }

        try:
            response = self.session.get(
                self.search_url,
                params=params,
                timeout=self.timeout
            )

            # 检查响应
            if response.status_code != 200:
                raise Exception(f"HTTP {response.status_code}")

            data = response.json()

            # 检查B站返回的code
            if data.get('code') != 0:
                # 如果是412错误（被限流），尝试抛出特定异常
                if data.get('code') == -412:
                    raise BilibiliRateLimitError(data.get('message', 'Rate limited'))
                raise BilibiliAPIError(data.get('message', 'API error'))

            # 解析结果
            result_list = data.get('data', {}).get('result', [])
            return self._parse_results(result_list)

        except requests.exceptions.Timeout:
            raise BilibiliTimeoutError("Request timeout")
        except requests.exceptions.RequestException as e:
            raise BilibiliRequestError(str(e))

    def _parse_results(self, raw_results: List[Dict]) -> List[Dict]:
        """解析API返回的结果"""
        results = []

        for item in raw_results:
            try:
                # 解析播放量 - 可能是数字或字符串
                play_val = item.get('play', 0)
                if isinstance(play_val, str):
                    if '万' in play_val:
                        play = int(float(play_val.replace('万', '')) * 10000)
                    elif play_val.isdigit():
                        play = int(play_val)
                    else:
                        play = 0
                else:
                    play = int(play_val) if play_val else 0

                # 获取标题和作者
                title = self._clean_html(item.get('title', ''))
                author = item.get('author', item.get('uname', ''))

                results.append({
                    'title': title,
                    'bvid': item.get('bvid', ''),
                    'aid': item.get('aid', ''),
                    'author': author,
                    'play': play,
                    'duration': item.get('duration', ''),
                    'description': item.get('description', ''),
                    'url': f"https://www.bilibili.com/video/{item.get('bvid', '')}",
                    'pubdate': item.get('pubdate', '')
                })
            except Exception as e:
                print(f"Parse error: {e}")
                continue

        return results

    def _clean_html(self, text: str) -> str:
        """清理HTML标签"""
        import re
        # 移除<em>标签但保留内容
        text = re.sub(r'<[^>]+>', '', text)
        return text.strip()

    def get_video_info(self, bvid: str) -> Dict:
        """获取视频详细信息"""
        url = f"https://api.bilibili.com/x/web-interface/view"
        params = {'bvid': bvid}

        response = self.session.get(url, params=params, timeout=self.timeout)
        data = response.json()

        if data.get('code') != 0:
            raise BilibiliAPIError(data.get('message', 'Failed to get video info'))

        return data.get('data', {})


class BilibiliAPIError(Exception):
    """B站API错误"""
    pass


class BilibiliRateLimitError(Exception):
    """B站限流错误"""
    pass


class BilibiliTimeoutError(Exception):
    """请求超时"""
    pass


class BilibiliRequestError(Exception):
    """请求错误"""
    pass