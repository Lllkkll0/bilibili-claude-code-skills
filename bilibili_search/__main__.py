"""
模块入口文件
"""

from .core import BilibiliSearch

def main():
    """命令行入口"""
    import argparse
    import sys
    import os

    # 确保UTF-8输出
    if sys.platform == 'win32':
        os.environ['PYTHONIOENCODING'] = 'utf-8'

    parser = argparse.ArgumentParser(description='Bilibili Search Tool')
    parser.add_argument('keyword', help='Search keyword')
    parser.add_argument('--limit', '-n', type=int, default=5, help='Result limit')
    parser.add_argument('--cookies', '-c', help='Cookie file path or JSON string')
    parser.add_argument('--method', '-m', choices=['auto', 'api', 'web', 'browser'],
                        default='auto', help='Search method')
    parser.add_argument('--output', '-o', help='Output file path')
    parser.add_argument('--format', '-f', choices=['json', 'markdown', 'table'],
                        default='table', help='Output format')

    args = parser.parse_args()

    # 解析cookies
    cookies = None
    if args.cookies:
        import json
        if os.path.isfile(args.cookies):
            # 从文件加载
            with open(args.cookies, 'r') as f:
                cookies = json.load(f)
        else:
            # 尝试JSON字符串
            try:
                cookies = json.loads(args.cookies)
            except:
                cookies = None

    # 执行搜索
    search = BilibiliSearch(cookies=cookies, method=args.method)
    results = search.search(args.keyword, args.limit)

    # 输出结果
    if args.format == 'table':
        print(f"\n| # | Title | Author | URL |")
        print(f"|---|-------|--------|-----|")
        for i, r in enumerate(results, 1):
            title = r.title[:40] + '...' if len(r.title) > 40 else r.title
            print(f"| {i} | {title} | {r.author[:15]} | {r.url} |")
    elif args.format == 'json':
        import json
        print(json.dumps([r.to_dict() for r in results], ensure_ascii=False, indent=2))
    elif args.format == 'markdown':
        print(f"# {args.keyword}\n")
        print(f"| # | Title | Author | URL |")
        print(f"|---|-------|--------|-----|")
        for i, r in enumerate(results, 1):
            title = r.title[:40] + '...' if len(r.title) > 40 else r.title
            print(f"| {i} | {title} | {r.author[:15]} | [{r.bvid}]({r.url}) |")

    # 保存到文件
    if args.output:
        if args.output.endswith('.json'):
            search.export_json(results, args.output)
        else:
            search.export_markdown(results, args.output, args.keyword)
        print(f"\nSaved to: {args.output}")


if __name__ == "__main__":
    main()