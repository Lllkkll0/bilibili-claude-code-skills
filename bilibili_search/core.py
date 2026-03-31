"""
Bilibili搜索核心模块
"""

import os
import json
import time
from typing import List, Optional, Dict, Union
from .api_client import BilibiliAPIClient
from .web_scraper import BilibiliWebScraper
from .browser_client import BilibiliBrowserClient


class VideoResult:
    """视频结果数据类"""

    def __init__(self, data: Dict):
        self.title = data.get('title', '')
        self.bvid = data.get('bvid', '')
        self.aid = data.get('aid', '')
        self.author = data.get('author', data.get('uploader', ''))
        self.play = data.get('play', data.get('view_count', 0))
        self.duration = data.get('duration', '')
        self.description = data.get('description', '')
        self.url = f"https://www.bilibili.com/video/{self.bvid}"
        self.pubdate = data.get('pubdate', data.get('upload_date', ''))
        self.id = self.bvid

    def to_dict(self) -> Dict:
        return {
            'title': self.title,
            'bvid': self.bvid,
            'aid': self.aid,
            'author': self.author,
            'play': self.play,
            'duration': self.duration,
            'description': self.description,
            'url': self.url,
            'pubdate': self.pubdate
        }

    def to_markdown(self, index: int) -> str:
        return f"| {index} | {self.title[:40]} | {self.play} | {self.author[:15]} | [{self.bvid}]({self.url}) |"

    def __repr__(self):
        return f"<VideoResult: {self.title[:20]}...>"


class BilibiliSearch:
    """B站搜索主类"""

    def __init__(
        self,
        cookies: Optional[str] = None,
        method: str = "auto",
        timeout: int = 30,
        delay: float = 1.0
    ):
        """
        初始化搜索器

        Args:
            cookies: Cookie文件路径或Cookie字符串
            method: 搜索方式 "auto", "api", "web", "browser"
            timeout: 请求超时时间(秒)
            delay: 请求间隔(秒)，避免被限流
        """
        self.cookies = self._load_cookies(cookies)
        self.timeout = timeout
        self.delay = delay
        self.method = method

        # 初始化各搜索客户端
        self.api_client = BilibiliAPIClient(
            cookies=self.cookies,
            timeout=timeout
        )
        self.web_scraper = BilibiliWebScraper(timeout=timeout)
        self.browser_client = None  # 延迟初始化

    def _load_cookies(self, cookies: Optional[Union[str, Dict]]) -> Optional[Dict]:
        """加载Cookie"""
        if not cookies:
            return None

        # 如果是字典，直接返回
        if isinstance(cookies, dict):
            return cookies

        if os.path.isfile(cookies):
            # 从文件加载
            cookie_dict = {}
            with open(cookies, 'r') as f:
                for line in f:
                    if line.strip() and not line.startswith('#'):
                        parts = line.strip().split('\t')
                        if len(parts) >= 7:
                            cookie_dict[parts[5]] = parts[6]
            return cookie_dict
        else:
            # 尝试解析为JSON
            try:
                return json.loads(cookies)
            except:
                return None

    def search(
        self,
        keyword: str,
        limit: int = 5,
        method: Optional[str] = None
    ) -> List[VideoResult]:
        """
        搜索视频

        Args:
            keyword: 搜索关键词
            limit: 返回结果数量
            method: 搜索方式，为None时使用默认方式

        Returns:
            视频结果列表
        """
        search_method = method or self.method

        # 尝试各方式直到成功
        methods_to_try = self._get_methods(search_method)

        last_error = None
        for m in methods_to_try:
            try:
                time.sleep(self.delay)
                results = self._search_with_method(keyword, limit, m)
                if results:
                    return results
            except Exception as e:
                last_error = e
                continue

        raise Exception(f"所有搜索方式都失败: {last_error}")

    def _get_methods(self, method: str) -> List[str]:
        """获取搜索方式优先级"""
        if method == "auto":
            return ["api", "web", "browser"]
        elif method == "browser":
            return ["browser"]
        elif method == "web":
            return ["web"]
        else:
            return ["api"]

    def _search_with_method(
        self,
        keyword: str,
        limit: int,
        method: str
    ) -> List[VideoResult]:
        """使用指定方式搜索"""
        if method == "api":
            data = self.api_client.search(keyword, limit)
            return [VideoResult(item) for item in data]
        elif method == "web":
            data = self.web_scraper.search(keyword, limit)
            return [VideoResult(item) for item in data]
        elif method == "browser":
            if not self.browser_client:
                self.browser_client = BilibiliBrowserClient()
            data = self.browser_client.search(keyword, limit)
            return [VideoResult(item) for item in data]
        else:
            raise ValueError(f"未知搜索方式: {method}")

    def search_batch(
        self,
        keywords: List[str],
        limit: int = 5,
        delay: float = 2.0
    ) -> Dict[str, List[VideoResult]]:
        """批量搜索"""
        results = {}
        for kw in keywords:
            try:
                results[kw] = self.search(kw, limit)
            except Exception as e:
                print(f"搜索 '{kw}' 失败: {e}")
                results[kw] = []
            time.sleep(delay)
        return results

    def export_json(
        self,
        results: List[VideoResult],
        filepath: str
    ):
        """导出为JSON"""
        data = [r.to_dict() for r in results]
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def export_markdown(
        self,
        results: List[VideoResult],
        filepath: str,
        title: str = "搜索结果"
    ):
        """导出为Markdown"""
        lines = [
            f"# {title}",
            "",
            "| # | 标题 | 播放量 | UP主 | BV号 |",
            "|---|-------|-------|------|------|"
        ]
        for i, r in enumerate(results, 1):
            lines.append(r.to_markdown(i))

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))

    def __repr__(self):
        return f"<BilibiliSearch(method={self.method}, cookies={'Yes' if self.cookies else 'No'})>"


def main():
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(description='B站视频搜索工具')
    parser.add_argument('keyword', help='搜索关键词')
    parser.add_argument('--limit', '-n', type=int, default=5, help='结果数量')
    parser.add_argument('--cookies', '-c', help='Cookie文件路径')
    parser.add_argument('--method', '-m', choices=['auto', 'api', 'web', 'browser'],
                        default='auto', help='搜索方式')
    parser.add_argument('--output', '-o', help='输出文件路径')
    parser.add_argument('--format', '-f', choices=['json', 'markdown', 'table'],
                        default='table', help='输出格式')

    args = parser.parse_args()

    # 执行搜索
    search = BilibiliSearch(cookies=args.cookies, method=args.method)
    results = search.search(args.keyword, args.limit)

    # 输出结果
    if args.format == 'table':
        print(f"\n| # | 标题 | 播放量 | UP主 | 链接 |")
        print(f"|---|-------|-------|------|------|")
        for i, r in enumerate(results, 1):
            print(r.to_markdown(i))
    elif args.format == 'json':
        print(json.dumps([r.to_dict() for r in results], ensure_ascii=False, indent=2))
    elif args.format == 'markdown':
        print(f"# {args.keyword} 搜索结果\n")
        print(f"| # | 标题 | 播放量 | UP主 | 链接 |")
        print(f"|---|-------|-------|------|------|")
        for i, r in enumerate(results, 1):
            print(r.to_markdown(i))

    # 保存到文件
    if args.output:
        if args.output.endswith('.json'):
            search.export_json(results, args.output)
        else:
            search.export_markdown(results, args.output, args.keyword)
        print(f"\n已保存到: {args.output}")


if __name__ == "__main__":
    main()