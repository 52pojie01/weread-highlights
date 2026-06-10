# -*- coding: utf-8 -*-
"""
CLI命令行接口

提供完整的命令行工具, 支持拉取笔记、生成卡片、年度报告等功能。
"""

import os
import sys
import click

from weread import __version__


@click.group()
@click.version_option(version=__version__, prog_name="weread-highlights")
def cli():
    """微信读书神来之笔收集器 - 拉取划线笔记, AI筛选金句, 生成精美卡片"""
    pass


@cli.command()
@click.option("--cookie", "-c", required=True, help="微信读书cookie字符串")
@click.option("--threshold", "-t", default=6.0, help="金句分数阈值(默认6.0)")
@click.option("--output", "-o", default=None, help="输出目录")
def collect(cookie: str, threshold: float, output: str):
    """拉取微信读书划线笔记并筛选金句"""
    from weread.collector import Collector

    collector = Collector(cookie=cookie, data_dir=output)
    click.echo("正在拉取书架信息...")
    quotes = collector.collect_all(score_threshold=threshold)
    click.echo(f"完成! 共筛选出 {len(quotes)} 条金句")
    for i, q in enumerate(quotes[:10], 1):
        score = q.get("score", {}).get("总分", 0)
        click.echo(f"  {i}. [{score}分] {q['text'][:40]}...")


@cli.command()
@click.option("--text", "-t", required=True, help="金句文本")
@click.option("--title", "-b", default="未知书名", help="书名")
@click.option("--author", "-a", default="", help="作者")
@click.option("--style", "-s", default="minimal_white", help="卡片风格")
@click.option("--output", "-o", default="card.png", help="输出文件路径")
def card(text: str, title: str, author: str, style: str, output: str):
    """生成单张金句卡片"""
    from weread.card_maker import CardMaker
    from weread.styles import get_style

    card_style = get_style(style)
    maker = CardMaker(style=card_style)
    path = maker.make_card(
        quote_text=text, book_title=title,
        author=author, output_path=output,
    )
    click.echo(f"卡片已生成: {path}")


@cli.command()
@click.option("--cookie", "-c", default=None, help="微信读书cookie(可选)")
@click.option("--style", "-s", default="minimal_white", help="卡片风格")
@click.option("--output", "-o", default=None, help="输出路径")
@click.option("--data-dir", "-d", default=None, help="数据目录")
def daily(cookie: str, style: str, output: str, data_dir: str):
    """每日一推: 生成今日金句卡片"""
    from weread.collector import Collector
    from weread.card_maker import CardMaker
    from weread.styles import get_style

    collector = Collector(cookie=cookie or "", data_dir=data_dir)
    quote = collector.get_daily_quote()

    if quote is None:
        click.echo("暂无金句数据, 请先使用 collect 命令拉取笔记")
        return

    card_style = get_style(style)
    maker = CardMaker(style=card_style)

    if output is None:
        output_dir = data_dir or os.path.expanduser("~/.weread-highlights")
        output = os.path.join(output_dir, "daily_card.png")

    path = maker.make_card(
        quote_text=quote.get("text", ""),
        book_title=quote.get("title", ""),
        author=quote.get("author", ""),
        output_path=output,
    )
    click.echo(f"今日金句卡片已生成: {path}")
    click.echo(f"  来源: {quote.get('title', '未知')} - {quote.get('author', '未知')}")
    click.echo(f"  金句: {quote.get('text', '')[:60]}...")


@cli.command()
@click.option("--year", "-y", default=None, type=int, help="年份(默认当前年)")
@click.option("--style", "-s", default="minimal_white", help="卡片风格")
@click.option("--output", "-o", default=None, help="PDF输出路径")
@click.option("--max-quotes", "-m", default=50, type=int, help="最多收录金句数")
@click.option("--data-dir", "-d", default=None, help="数据目录")
def annual(year: int, style: str, output: str, max_quotes: int, data_dir: str):
    """生成年度阅读精华PDF"""
    from weread.annual import AnnualReport
    from weread.styles import get_style

    card_style = get_style(style)
    report = AnnualReport(data_dir=data_dir, style=card_style)

    from datetime import datetime
    year = year or datetime.now().year

    if output is None:
        output_dir = data_dir or os.path.expanduser("~/.weread-highlights")
        output = os.path.join(output_dir, f"annual_{year}_report.pdf")

    try:
        path = report.generate_pdf(year=year, output_path=output, max_quotes=max_quotes)
        click.echo(f"年度报告已生成: {path}")
    except ValueError as e:
        click.echo(f"生成失败: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option("--data-dir", "-d", default=None, help="数据目录")
def list_styles(data_dir: str):
    """列出所有可用的卡片风格"""
    from weread.styles import ALL_STYLES

    click.echo("可用的卡片风格:")
    for key, style in ALL_STYLES.items():
        click.echo(f"  {key:20s} - {style.name}")


@cli.command()
@click.option("--data-dir", "-d", default=None, help="数据目录")
def stats(data_dir: str):
    """查看金句统计信息"""
    from weread.collector import Collector

    collector = Collector(cookie="", data_dir=data_dir)
    quotes = collector.load_quotes()

    if not quotes:
        click.echo("暂无金句数据")
        return

    # 统计信息
    total = len(quotes)
    books = set(q.get("title", "") for q in quotes)
    levels = {}
    for q in quotes:
        level = q.get("score", {}).get("等级", "未知")
        levels[level] = levels.get(level, 0) + 1

    click.echo(f"金句总数: {total}")
    click.echo(f"涉及书籍: {len(books)} 本")
    click.echo("等级分布:")
    for level, count in sorted(levels.items()):
        click.echo(f"  {level}: {count} 条")


def main():
    """入口函数"""
    cli()


if __name__ == "__main__":
    main()
