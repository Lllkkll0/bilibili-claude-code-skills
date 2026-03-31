"""
B站浏览器自动化客户端
支持 Selenium 和 Playwright 两种方式
"""

from typing import List, Dict, Optional


class BilibiliBrowserClient:
    """B站浏览器自动化客户端"""

    def __init__(self, driver: str = "selenium"):
        """
        初始化浏览器客户端

        Args:
            driver: 使用的驱动 "selenium" 或 "playwright"
        """
        self.driver_type = driver
        self.driver = None

    def _init_selenium(self):
        """初始化Selenium"""
        try:
            from selenium import webdriver
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC
            from selenium.webdriver.chrome.options import Options

            options = Options()
            options.add_argument('--headless')  # 无头模式
            options.add_argument('--disable-gpu')
            options.add_argument('--no-sandbox')

            self.driver = webdriver.Chrome(options=options)
            self.by = By
            self.wait = WebDriverWait
            self.ec = EC

            return True
        except ImportError:
            print("Selenium未安装，请运行: pip install selenium")
            return False

    def _init_playwright(self):
        """初始化Playwright"""
        try:
            from playwright.sync_api import sync_playwright

            self.playwright = sync_playwright().start()
            self.browser = self.playwright.chromium.launch(headless=True)
            self.context = self.browser.new_context()
            self.page = self.context.new_page()

            return True
        except ImportError:
            print("Playwright未安装，请运行: pip install playwright && playwright install chromium")
            return False

    def search(self, keyword: str, limit: int = 5) -> List[Dict]:
        """
        使用浏览器搜索视频

        Args:
            keyword: 搜索关键词
            limit: 结果数量

        Returns:
            视频信息列表
        """
        if self.driver_type == "selenium":
            return self._search_selenium(keyword, limit)
        else:
            return self._search_playwright(keyword, limit)

    def _search_selenium(self, keyword: str, limit: int) -> List[Dict]:
        """使用Selenium搜索"""
        if not self.driver:
            if not self._init_selenium():
                raise BrowserError("无法初始化Selenium")

        try:
            # 打开搜索页面
            url = f"https://search.bilibili.com/video?keyword={keyword}"
            self.driver.get(url)

            # 等待页面加载
            self.wait(self.driver, 10).until(
                self.ec.presence_of_element_located((By.CLASS_NAME, "video-item"))
            )

            # 提取视频信息
            items = self.driver.find_elements(By.CSS_SELECTOR, ".video-item")[:limit]
            results = []

            for item in items:
                try:
                    title = item.find_element(By.CSS_SELECTOR, ".title").text
                    link = item.find_element(By.CSS_SELECTOR, "a").get_attribute("href")
                    bvid = self._extract_bvid(link)

                    # 可选的额外信息
                    try:
                        author = item.find_element(By.CSS_SELECTOR, ".up-name").text
                    except:
                        author = ""

                    results.append({
                        'title': title,
                        'bvid': bvid,
                        'aid': '',
                        'author': author,
                        'play': 0,
                        'duration': '',
                        'description': '',
                        'url': link,
                        'pubdate': ''
                    })
                except:
                    continue

            return results

        except Exception as e:
            raise BrowserError(f"Selenium搜索失败: {e}")

    def _search_playwright(self, keyword: str, limit: int) -> List[Dict]:
        """使用Playwright搜索"""
        if not hasattr(self, 'browser'):
            if not self._init_playwright():
                raise BrowserError("无法初始化Playwright")

        try:
            url = f"https://search.bilibili.com/video?keyword={keyword}"
            self.page.goto(url)

            # 等待加载
            self.page.wait_for_selector(".video-item", timeout=10000)

            # 提取视频信息
            items = self.page.query_selector_all(".video-item")[:limit]
            results = []

            for item in items:
                try:
                    title_elem = item.query_selector(".title")
                    title = title_elem.inner_text() if title_elem else ""

                    link_elem = item.query_selector("a")
                    link = link_elem.get_attribute("href") if link_elem else ""
                    bvid = self._extract_bvid(link)

                    results.append({
                        'title': title,
                        'bvid': bvid,
                        'aid': '',
                        'author': '',
                        'play': 0,
                        'duration': '',
                        'description': '',
                        'url': link,
                        'pubdate': ''
                    })
                except:
                    continue

            return results

        except Exception as e:
            raise BrowserError(f"Playwright搜索失败: {e}")

    def _extract_bvid(self, url: str) -> str:
        """从URL提取BV号"""
        import re
        if not url:
            return ''
        match = re.search(r'BV[\w]+', url)
        return match.group(0) if match else ''

    def close(self):
        """关闭浏览器"""
        if self.driver_type == "selenium" and self.driver:
            self.driver.quit()
        elif hasattr(self, 'browser'):
            self.browser.close()
            if hasattr(self, 'playwright'):
                self.playwright.stop()

    def __del__(self):
        self.close()


class BrowserError(Exception):
    """浏览器错误"""
    pass