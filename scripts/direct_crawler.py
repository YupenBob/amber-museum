#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
琥珀博物馆 - 直接爬虫（不使用 Wayback Machine）
目标：直接抓取博客园/Gist 的技术文章
"""

import os
import json
import time
import requests
from datetime import datetime
from typing import List, Dict
from bs4 import BeautifulSoup

# 配置
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
CUTOFF_YEAR = 2020

class CnblogsCrawler:
    """博客园爬虫"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
        })
    
    def search_articles(self, keyword: str, page: int = 1) -> List[Dict]:
        """搜索博客园文章"""
        results = []
        
        try:
            url = f"https://zzk.cnblogs.com/s/blog"
            params = {
                'w': keyword,
                'p': page
            }
            
            response = self.session.get(url, params=params, timeout=30)
            if response.status_code == 200:
                results = self._parse_cnblogs_search(response.text, keyword)
            
            time.sleep(2)  # 避免请求过快
            
        except Exception as e:
            print(f"[博客园] 搜索 {keyword} 失败：{e}")
        
        return results
    
    def _parse_cnblogs_search(self, html: str, keyword: str) -> List[Dict]:
        """解析博客园搜索结果"""
        articles = []
        soup = BeautifulSoup(html, 'html.parser')
        
        for item in soup.find_all('div', class_='searchItem'):
            try:
                title_elem = item.find('a', class_='searchResultTitle')
                if not title_elem:
                    continue
                
                title = title_elem.get_text(strip=True)
                link = title_elem.get('href', '')
                
                # 提取摘要
                content_elem = item.find('span', class_='searchCon')
                content = content_elem.get_text(strip=True) if content_elem else ''
                
                # 提取时间
                time_elem = item.find('span', class_='date')
                post_time = None
                if time_elem:
                    time_str = time_elem.get_text(strip=True)
                    try:
                        post_time = datetime.strptime(time_str, '%Y-%m-%d %H:%M')
                    except:
                        pass
                
                # 过滤 2020 年后的内容
                if post_time and post_time.year > CUTOFF_YEAR:
                    continue
                
                articles.append({
                    'source': 'cnblogs',
                    'title': title,
                    'content': content,
                    'link': link,
                    'keyword': keyword,
                    'post_time': post_time.isoformat() if post_time else None,
                    'timestamp': int(post_time.timestamp()) if post_time else None,
                    'crawled_at': datetime.now().isoformat()
                })
                
            except Exception as e:
                continue
        
        return articles
    
    def save_results(self, results: List[Dict], keyword: str):
        """保存结果"""
        output_path = os.path.join(DATA_DIR, 'cnblogs', f'{keyword}_{datetime.now().strftime("%Y%m%d_%H%M")}.json')
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        print(f"[博客园] 保存 {len(results)} 条结果到 {output_path}")


def main():
    """主函数"""
    crawler = CnblogsCrawler()
    all_results = []
    
    print("=" * 60)
    print("琥珀博物馆 - 博客园爬虫（2020 年前）")
    print("=" * 60)
    
    # 技术关键词
    keywords = ['汇编', '内核', '算法', '数据结构', '操作系统']
    
    for keyword in keywords:
        print(f"\n[博客园] 搜索 {keyword}...")
        results = crawler.search_articles(keyword, page=1)
        all_results.extend(results)
        print(f"[博客园] 找到 {len(results)} 条结果")
    
    # 保存结果
    if all_results:
        # 合并保存
        output_path = os.path.join(DATA_DIR, 'cnblogs', f'all_{datetime.now().strftime("%Y%m%d")}.json')
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(all_results, f, ensure_ascii=False, indent=2)
        print(f"\n[博客园] 总共找到 {len(all_results)} 条结果")
    else:
        print("\n[博客园] 未找到结果")
    
    print("\n" + "=" * 60)
    print("爬虫完成")
    print("=" * 60)


if __name__ == '__main__':
    main()
