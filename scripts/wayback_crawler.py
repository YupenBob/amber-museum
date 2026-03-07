#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
琥珀博物馆 - Wayback Machine 爬虫
目标：通过 archive.org 获取 2015 年前的技术内容存档
"""

import os
import json
import time
import requests
from datetime import datetime
from typing import List, Dict, Optional

# 配置
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
CUTOFF_YEAR = 2020  # 修改为 2020 年前

# 技术关键词（中文）
TECH_KEYWORDS = [
    'assembly', 'kernel', 'driver', 'protocol', 'algorithm',
    'reverse-engineering', 'compiler', 'linker', 'register', 'memory-management',
    'tcp-ip', 'operating-system', 'data-structure', 'algorithm-design'
]

class WaybackCrawler:
    """Wayback Machine 爬虫"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def search_by_url_pattern(self, domain: str, pattern: str, from_year: int, to_year: int) -> List[Dict]:
        """通过 URL 模式搜索 Wayback Machine 存档"""
        results = []
        
        try:
            # Wayback Machine CDX API
            url = "https://web.archive.org/cdx/search/cdx"
            params = {
                'url': f'{domain}{pattern}',
                'from': from_year,
                'to': to_year,
                'output': 'json',
                'fl': 'original,timestamp,title',
                'limit': 100
            }
            
            response = self.session.get(url, params=params, timeout=30)
            if response.status_code == 200:
                data = response.json()
                # 跳过表头
                if len(data) > 1:
                    for item in data[1:]:
                        if len(item) >= 3:
                            results.append({
                                'original_url': item[0],
                                'timestamp': item[1],
                                'title': item[2] if item[2] else 'Unknown'
                            })
            
            time.sleep(1)  # 避免请求过快
            
        except Exception as e:
            print(f"[Wayback] 搜索 {domain}{pattern} 失败：{e}")
        
        return results
    
    def get_archived_content(self, url: str, timestamp: str) -> Optional[str]:
        """获取存档页面内容"""
        try:
            # 构建存档 URL
            archived_url = f"https://web.archive.org/web/{timestamp}id_/{url}"
            
            response = self.session.get(archived_url, timeout=30)
            if response.status_code == 200:
                return response.text
            
        except Exception as e:
            print(f"[Wayback] 获取存档内容失败 {url}: {e}")
        
        return None
    
    def save_results(self, results: List[Dict], filename: str):
        """保存结果到 JSON 文件"""
        output_path = os.path.join(DATA_DIR, 'wayback', filename)
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        print(f"[Wayback] 保存 {len(results)} 条结果到 {output_path}")


def main():
    """主函数"""
    crawler = WaybackCrawler()
    all_results = []
    
    print("=" * 60)
    print("琥珀博物馆 - Wayback Machine 爬虫")
    print("目标：获取 2015 年前的技术内容存档")
    print("=" * 60)
    
    # 搜索技术博客/论坛存档
    targets = [
        # 技术博客
        ('blog.csdn.net', '/'),
        ('www.cnblogs.com', '/'),
        # GitHub Gist
        ('gist.github.com', '/'),
        # 技术论坛
        ('www.oschina.net', '/'),
        ('www.ibm.com/developerworks/cn/'),
    ]
    
    for domain, pattern in targets:
        print(f"\n[Wayback] 搜索 {domain}{pattern}...")
        results = crawler.search_by_url_pattern(
            domain=domain,
            pattern=pattern,
            from_year=2010,
            to_year=2020  # 修改为 2020 年前
        )
        all_results.extend(results)
        print(f"[Wayback] 找到 {len(results)} 条存档")
    
    # 保存结果
    if all_results:
        crawler.save_results(all_results, f'wayback_results_{datetime.now().strftime("%Y%m%d")}.json')
        print(f"\n[Wayback] 总共找到 {len(all_results)} 条存档")
    else:
        print("\n[Wayback] 未找到存档内容")
    
    print("\n" + "=" * 60)
    print("爬虫完成")
    print("=" * 60)


if __name__ == '__main__':
    main()
