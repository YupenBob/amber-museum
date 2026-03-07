#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
琥珀博物馆 - 数据爬虫脚本
目标：抓取 2015 年前的技术内容（贴吧、博客园、GitHub Gist）
"""

import os
import json
import time
import requests
from datetime import datetime
from bs4 import BeautifulSoup
from typing import List, Dict, Optional

# 配置
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
CUTOFF_YEAR = 2015  # 只抓取 2015 年前的内容

# 贴吧关键词（技术向）
TIEBA_KEYWORDS = [
    '汇编', '内核', '驱动', '协议', '算法',
    '逆向', '编译', '链接器', '寄存器', '内存管理',
    'TCP/IP', '操作系统', '数据结构', '算法设计'
]

# 博客园技术分类
CNBLOGS_CATEGORIES = [
    'algorithm', 'data-structure', 'os', 'network',
    'reverse-engineering', 'assembly', 'linux'
]


class TiebaCrawler:
    """贴吧爬虫"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def search_by_keyword(self, keyword: str, max_pages: int = 5) -> List[Dict]:
        """按关键词搜索贴吧帖子"""
        results = []
        
        for page in range(max_pages):
            try:
                # 贴吧搜索 API（模拟）
                url = f"https://tieba.baidu.com/f/search/res"
                params = {
                    'isnew': 1,
                    'qw': keyword,
                    'rn': 20,  # 每页 20 条
                    'pn': page + 1,
                    'sm': '1',  # 按时间排序
                }
                
                response = self.session.get(url, params=params, timeout=10)
                if response.status_code == 200:
                    posts = self._parse_tieba_search(response.text, keyword)
                    results.extend(posts)
                
                time.sleep(1)  # 避免请求过快
                
            except Exception as e:
                print(f"[贴吧] 搜索 {keyword} 第{page}页失败：{e}")
        
        return results
    
    def _parse_tieba_search(self, html: str, keyword: str) -> List[Dict]:
        """解析贴吧搜索结果"""
        posts = []
        soup = BeautifulSoup(html, 'html.parser')
        
        # 查找帖子列表（根据贴吧实际结构调整）
        for item in soup.find_all('div', class_='s_post'):
            try:
                title_elem = item.find('span', class_='p_title')
                if not title_elem:
                    continue
                
                title = title_elem.get_text(strip=True)
                link = title_elem.find('a').get('href', '') if title_elem.find('a') else ''
                
                # 提取时间
                time_elem = item.find('font', color='#999999')
                post_time = None
                if time_elem:
                    time_str = time_elem.get_text(strip=True)
                    post_time = self._parse_time_string(time_str)
                
                # 过滤 2015 年后的内容
                if post_time and post_time.year >= CUTOFF_YEAR:
                    continue
                
                # 提取摘要
                content_elem = item.find('div', class_='p_content')
                content = content_elem.get_text(strip=True) if content_elem else ''
                
                # 提取贴吧名称
                forum_elem = item.find('a', class_='p_forum')
                forum = forum_elem.get_text(strip=True) if forum_elem else ''
                
                posts.append({
                    'source': 'tieba',
                    'title': title,
                    'content': content,
                    'link': f"https://tieba.baidu.com{link}" if link else '',
                    'forum': forum,
                    'keyword': keyword,
                    'post_time': post_time.isoformat() if post_time else None,
                    'timestamp': int(post_time.timestamp()) if post_time else None,
                    'crawled_at': datetime.now().isoformat()
                })
                
            except Exception as e:
                continue
        
        return posts
    
    def _parse_time_string(self, time_str: str) -> Optional[datetime]:
        """解析时间字符串"""
        # 处理各种时间格式
        formats = [
            '%Y-%m-%d %H:%M',
            '%Y-%m-%d',
            '%Y/%m/%d',
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(time_str, fmt)
            except ValueError:
                continue
        
        return None
    
    def save_results(self, posts: List[Dict], keyword: str):
        """保存抓取结果"""
        output_dir = os.path.join(DATA_DIR, 'tieba')
        os.makedirs(output_dir, exist_ok=True)
        
        # 按关键词保存
        output_file = os.path.join(output_dir, f'{keyword}_{datetime.now().strftime("%Y%m%d")}.json')
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(posts, f, ensure_ascii=False, indent=2)
        
        print(f"[贴吧] 已保存 {len(posts)} 条帖子到 {output_file}")


class CnblogsCrawler:
    """博客园爬虫"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def search_by_category(self, category: str, max_pages: int = 5) -> List[Dict]:
        """按分类搜索博客园文章"""
        results = []
        
        for page in range(max_pages):
            try:
                url = f"https://www.cnblogs.com/category/{category}/p/{page + 1}.html"
                
                response = self.session.get(url, timeout=10)
                if response.status_code == 200:
                    articles = self._parse_cnblogs_search(response.text, category)
                    results.extend(articles)
                
                time.sleep(1)
                
            except Exception as e:
                print(f"[博客园] 搜索 {category} 第{page}页失败：{e}")
        
        return results
    
    def _parse_cnblogs_search(self, html: str, category: str) -> List[Dict]:
        """解析博客园搜索结果"""
        articles = []
        soup = BeautifulSoup(html, 'html.parser')
        
        for item in soup.find_all('div', class_='post_item'):
            try:
                title_elem = item.find('a', class_='post_item_title')
                if not title_elem:
                    continue
                
                title = title_elem.get_text(strip=True)
                link = title_elem.get('href', '')
                
                # 提取时间
                date_elem = item.find('span', class_='post_item_foot_date')
                post_time = None
                if date_elem:
                    time_str = date_elem.get_text(strip=True)
                    post_time = self._parse_time_string(time_str)
                
                # 过滤 2015 年后的内容
                if post_time and post_time.year >= CUTOFF_YEAR:
                    continue
                
                # 提取摘要
                summary_elem = item.find('p', class_='post_item_summary')
                summary = summary_elem.get_text(strip=True) if summary_elem else ''
                
                # 提取作者
                author_elem = item.find('a', class_='post_item_foot_nick')
                author = author_elem.get_text(strip=True) if author_elem else ''
                
                articles.append({
                    'source': 'cnblogs',
                    'title': title,
                    'content': summary,
                    'link': link,
                    'category': category,
                    'author': author,
                    'post_time': post_time.isoformat() if post_time else None,
                    'timestamp': int(post_time.timestamp()) if post_time else None,
                    'crawled_at': datetime.now().isoformat()
                })
                
            except Exception as e:
                continue
        
        return articles
    
    def _parse_time_string(self, time_str: str) -> Optional[datetime]:
        """解析时间字符串"""
        formats = [
            '%Y-%m-%d %H:%M',
            '%Y-%m-%d',
            '%Y/%m/%d',
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(time_str, fmt)
            except ValueError:
                continue
        
        return None
    
    def save_results(self, articles: List[Dict], category: str):
        """保存抓取结果"""
        output_dir = os.path.join(DATA_DIR, 'cnblogs')
        os.makedirs(output_dir, exist_ok=True)
        
        output_file = os.path.join(output_dir, f'{category}_{datetime.now().strftime("%Y%m%d")}.json')
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(articles, f, ensure_ascii=False, indent=2)
        
        print(f"[博客园] 已保存 {len(articles)} 篇文章到 {output_file}")


class GistCrawler:
    """GitHub Gist 爬虫"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def search_by_keyword(self, keyword: str, max_pages: int = 3) -> List[Dict]:
        """按关键词搜索 Gist"""
        results = []
        
        for page in range(max_pages):
            try:
                url = f"https://gist.github.com/search"
                params = {
                    'q': keyword,
                    'p': page + 1,
                    's': 'created',  # 按创建时间排序
                    'o': 'asc'  # 从旧到新
                }
                
                response = self.session.get(url, params=params, timeout=10)
                if response.status_code == 200:
                    gists = self._parse_gist_search(response.text, keyword)
                    results.extend(gists)
                
                time.sleep(2)  # GitHub 限流较严
                
            except Exception as e:
                print(f"[Gist] 搜索 {keyword} 第{page}页失败：{e}")
        
        return results
    
    def _parse_gist_search(self, html: str, keyword: str) -> List[Dict]:
        """解析 Gist 搜索结果"""
        gists = []
        soup = BeautifulSoup(html, 'html.parser')
        
        for item in soup.find_all('li', class_='gist-list-item'):
            try:
                title_elem = item.find('a', class_='gist-list-link')
                if not title_elem:
                    continue
                
                title = title_elem.get_text(strip=True)
                link = title_elem.get('href', '')
                
                # 提取时间
                time_elem = item.find('relative-time')
                post_time = None
                if time_elem:
                    time_str = time_elem.get('datetime', '')
                    post_time = self._parse_time_string(time_str)
                
                # 过滤 2015 年后的内容
                if post_time and post_time.year >= CUTOFF_YEAR:
                    continue
                
                # 提取描述
                desc_elem = item.find('p', class_='gist-list-description')
                description = desc_elem.get_text(strip=True) if desc_elem else ''
                
                # 提取作者
                author_elem = item.find('a', class_='gist-list-user')
                author = author_elem.get_text(strip=True) if author_elem else ''
                
                gists.append({
                    'source': 'gist',
                    'title': title,
                    'description': description,
                    'link': f"https://gist.github.com{link}" if link else '',
                    'author': author,
                    'keyword': keyword,
                    'post_time': post_time.isoformat() if post_time else None,
                    'timestamp': int(post_time.timestamp()) if post_time else None,
                    'crawled_at': datetime.now().isoformat()
                })
                
            except Exception as e:
                continue
        
        return gists
    
    def _parse_time_string(self, time_str: str) -> Optional[datetime]:
        """解析时间字符串"""
        try:
            return datetime.fromisoformat(time_str.replace('Z', '+00:00'))
        except:
            return None
    
    def save_results(self, gists: List[Dict], keyword: str):
        """保存抓取结果"""
        output_dir = os.path.join(DATA_DIR, 'gist')
        os.makedirs(output_dir, exist_ok=True)
        
        output_file = os.path.join(output_dir, f'{keyword}_{datetime.now().strftime("%Y%m%d")}.json')
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(gists, f, ensure_ascii=False, indent=2)
        
        print(f"[Gist] 已保存 {len(gists)} 个代码片段到 {output_file}")


def main():
    """主函数 - 执行所有爬虫"""
    print("=" * 60)
    print("🦀 琥珀博物馆 - 数据爬虫启动")
    print(f"📅 时间：{datetime.now().isoformat()}")
    print(f"🎯 目标：抓取 2015 年前的技术内容")
    print("=" * 60)
    
    # 贴吧爬虫
    print("\n【贴吧爬虫】")
    tieba_crawler = TiebaCrawler()
    all_tieba_posts = []
    
    for keyword in TIEBA_KEYWORDS[:3]:  # 先测试前 3 个关键词
        print(f"  搜索关键词：{keyword}")
        posts = tieba_crawler.search_by_keyword(keyword, max_pages=3)
        all_tieba_posts.extend(posts)
        tieba_crawler.save_results(posts, keyword)
        time.sleep(2)
    
    print(f"  贴吧总计：{len(all_tieba_posts)} 条")
    
    # 博客园爬虫
    print("\n【博客园爬虫】")
    cnblogs_crawler = CnblogsCrawler()
    all_cnblogs_articles = []
    
    for category in CNBLOGS_CATEGORIES[:3]:  # 先测试前 3 个分类
        print(f"  搜索分类：{category}")
        articles = cnblogs_crawler.search_by_category(category, max_pages=3)
        all_cnblogs_articles.extend(articles)
        cnblogs_crawler.save_results(articles, category)
        time.sleep(2)
    
    print(f"  博客园总计：{len(all_cnblogs_articles)} 篇")
    
    # Gist 爬虫
    print("\n【GitHub Gist 爬虫】")
    gist_crawler = GistCrawler()
    all_gist_items = []
    
    gist_keywords = ['algorithm', 'data-structure', 'kernel', 'driver', 'assembly']
    for keyword in gist_keywords[:3]:
        print(f"  搜索关键词：{keyword}")
        gists = gist_crawler.search_by_keyword(keyword, max_pages=2)
        all_gist_items.extend(gists)
        gist_crawler.save_results(gists, keyword)
        time.sleep(3)
    
    print(f"  Gist 总计：{len(all_gist_items)} 个")
    
    # 汇总统计
    total = len(all_tieba_posts) + len(all_cnblogs_articles) + len(all_gist_items)
    print("\n" + "=" * 60)
    print(f"📊 抓取完成统计:")
    print(f"   贴吧：{len(all_tieba_posts)} 条")
    print(f"   博客园：{len(all_cnblogs_articles)} 篇")
    print(f"   Gist: {len(all_gist_items)} 个")
    print(f"   总计：{total} 条")
    print("=" * 60)
    
    return total


if __name__ == '__main__':
    main()
