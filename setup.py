from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="bilibili-search-tool",
    version="1.0.0",
    author="Lllkkll0",
    author_email="",
    description="A stable Bilibili video search tool",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/Lllkkll0/bilibili-search-tool",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=[
        "requests>=2.28.0",
        "httpx>=0.24.0",
        "beautifulsoup4>=4.9.0",
        "lxml>=4.9.0",
        "pyyaml>=6.0",
    ],
    extras_require={
        "selenium": ["selenium>=4.0"],
        "playwright": ["playwright>=1.30"],
    },
    entry_points={
        "console_scripts": [
            "bilibili-search=bilibili_search.__main__:main",
        ],
    },
)