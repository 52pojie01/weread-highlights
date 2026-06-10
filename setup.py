# -*- coding: utf-8 -*-
from setuptools import setup, find_packages

setup(
    name="weread-highlights",
    version="1.0.0",
    description="微信读书神来之笔收集器 - 拉取划线笔记, AI筛选金句, 生成精美卡片",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    author="52pojie01",
    python_requires=">=3.10",
    packages=find_packages(),
    install_requires=[
        "Pillow>=10.0.0",
        "requests>=2.28.0",
        "click>=8.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "weread=weread.cli:main",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
)
