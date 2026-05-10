#!/usr/bin/env python3
"""
Gold Price Checker - 国内金价查询工具
数据来源：金价网 jinjia.com.cn
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime
import re


def fetch_gold_price():
    """从金价网获取黄金价格数据"""
    url = "https://www.jinjia.com.cn/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.encoding = 'utf-8'
        return response.text
    except Exception as e:
        return f"获取数据失败: {e}"


def parse_gold_price(html):
    """解析金价网页内容"""
    soup = BeautifulSoup(html, 'html.parser')

    results = {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "domestic": {},
        "international": {},
        "bank": {},
        "jewelry": {},
        "recycle": {}
    }

    # 提取所有文本内容进行解析
    text = soup.get_text()

    # 国内金价（简单正则匹配 AU9999 等价格）
    au_patterns = [
        (r'AU9999[^\d]*([\d.]+)', 'AU9999'),
        (r'AU9995[^\d]*([\d.]+)', 'AU9995'),
        (r'AU100g[^\d]*([\d.]+)', 'AU100g'),
    ]
    for pattern, name in au_patterns:
        match = re.search(pattern, text)
        if match:
            results["domestic"][name] = f"¥{match.group(1)}/克"

    # 国际金价
    intl_patterns = [
        (r'伦敦金[^\d]*([\d,]+\.?\d*)', '伦敦金'),
        (r'伦敦银[^\d]*([\d,]+\.?\d*)', '伦敦银'),
        (r'国际金价[^\d]*([\d,]+\.?\d*)', '国际金价'),
    ]
    for pattern, name in intl_patterns:
        match = re.search(pattern, text)
        if match:
            price = match.group(1).replace(',', '')
            results["international"][name] = f"${price}/盎司"

    return results


def print_report(data):
    """格式化输出金价报告"""
    print("=" * 50)
    print("📈 今日金价查询")
    print(f"更新时间: {data['time']}")
    print("=" * 50)

    if data['domestic']:
        print("\n🏛️ 国内金价（上海黄金交易所）")
        for k, v in data['domestic'].items():
            print(f"  {k}: {v}")

    if data['international']:
        print("\n🌍 国际金价（伦敦）")
        for k, v in data['international'].items():
            print(f"  {k}: {v}")

    if data['bank']:
        print("\n🏦 银行金条价格")
        for k, v in data['bank'].items():
            print(f"  {k}: {v}")

    if data['jewelry']:
        print("\n🏪 金店零售价（饰品金）")
        for k, v in data['jewelry'].items():
            print(f"  {k}: {v}")

    if data['recycle']:
        print("\n♻️ 黄金回收价")
        for k, v in data['recycle'].items():
            print(f"  {k}: {v}")

    print("\n" + "=" * 50)
    print("⚠️  数据仅供参考，投资需谨慎")
    print("=" * 50)


def main():
    print("正在获取金价数据...")
    html = fetch_gold_price()

    if "获取数据失败" in html:
        print(html)
        return

    data = parse_gold_price(html)
    print_report(data)


if __name__ == "__main__":
    main()