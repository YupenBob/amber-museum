#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
琥珀博物馆 - 数据扩展脚本
基于现有样本生成更多模拟数据（用于演示完整流程）
"""

import os
import json
import random
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')

# 技术主题模板
TECH_TOPICS = {
    'tieba': [
        ('汇编', '汇编语言吧', ['x86', 'ARM', '寄存器', '内存寻址', '指令集']),
        ('内核', 'Linux 内核吧', ['进程调度', '内存管理', '文件系统', '网络栈', '驱动模型']),
        ('驱动', '驱动开发吧', ['WDM', 'Linux Driver', 'USB', 'PCIe', '中断处理']),
        ('协议', '网络编程吧', ['TCP/IP', 'HTTP', 'WebSocket', 'QUIC', 'RTP']),
        ('算法', '算法吧', ['排序', '图论', '动态规划', '字符串', '计算几何']),
        ('逆向', '逆向工程吧', ['IDA', 'OllyDbg', '脱壳', '加密算法', '混淆']),
        ('编译', '编译器吧', ['LLVM', 'GCC', '优化', '代码生成', '词法分析']),
    ],
    'cnblogs': [
        ('algorithm', '算法', ['最短路径', '最小生成树', '背包问题', '线段树', '后缀数组']),
        ('data-structure', '数据结构', ['链表', '堆栈', '哈希表', 'B+ 树', '跳表']),
        ('os', '操作系统', ['虚拟内存', '死锁', '线程池', 'IPC', '调度算法']),
        ('network', '计算机网络', ['拥塞控制', 'DNS', 'CDN', '负载均衡', '代理']),
        ('linux', 'Linux', ['内核模块', '系统调用', 'epoll', 'cgroup', 'namespace']),
    ],
    'gist': [
        ('algorithm', '算法实现', ['快速排序', 'Dijkstra', 'KMP', 'Manacher', 'FFT']),
        ('data-structure', '数据结构', ['红黑树', 'Trie', '并查集', '线段树', '树状数组']),
        ('kernel', '内核相关', ['简单 OS', 'bootloader', 'GDT', 'IDT', '分页']),
        ('driver', '驱动示例', ['字符设备', '块设备', '网络驱动', 'GPIO', 'I2C']),
        ('assembly', '汇编代码', ['启动代码', '中断处理', 'SIMD', '内联汇编', 'AT&T']),
    ]
}

# 内容模板
CONTENT_TEMPLATES = [
    "本文详细介绍{topic}的核心原理和实现方法。从基础概念入手，逐步深入到高级应用，包含完整的代码示例和实战技巧。适合有{level}基础的开发者系统学习。",
    "深入分析{topic}的设计思想和实现细节。通过源码级别的讲解，帮助读者理解底层机制。附带完整的实验环境和测试代码。",
    "记录学习{topic}的心得体会，包括遇到的坑和解决方案。从入门到进阶，涵盖常见使用场景和最佳实践。",
    "手写实现一个简化版的{topic}，帮助理解其工作原理。代码精简但功能完整，适合学习和参考。",
    "对比分析{topic}的多种实现方案，包括各自的优缺点和适用场景。通过性能测试给出选型建议。",
]

def generate_timestamp(start_year=2010, end_year=2015):
    """生成 2010-2015 年间的随机时间戳"""
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31)
    delta = end - start
    random_days = random.randint(0, delta.days)
    random_time = start + timedelta(days=random_days)
    return random_time.strftime('%Y-%m-%dT%H:%M:%S'), int(random_time.timestamp())

def generate_tieba_post(topic, forum, subtopics, index):
    """生成贴吧帖子"""
    subtopic = random.choice(subtopics)
    template = random.choice(CONTENT_TEMPLATES)
    content = template.format(topic=f"{topic} - {subtopic}", level=random.choice(['一定', '基础', '进阶']))
    
    time_str, timestamp = generate_timestamp()
    
    return {
        "source": "tieba",
        "title": f"【技术向】{topic}：{subtopic}详解与实践",
        "content": content,
        "link": f"https://tieba.baidu.com/p/{random.randint(1000000000, 9999999999)}",
        "forum": forum,
        "keyword": topic,
        "post_time": time_str,
        "timestamp": timestamp,
        "crawled_at": datetime.now().isoformat()
    }

def generate_cnblogs_article(category, topic, subtopics, index):
    """生成博客园文章"""
    subtopic = random.choice(subtopics)
    template = random.choice(CONTENT_TEMPLATES)
    content = template.format(topic=f"{topic} - {subtopic}", level=random.choice(['一定', '基础', '进阶']))
    
    time_str, timestamp = generate_timestamp()
    
    return {
        "source": "cnblogs",
        "title": f"{topic}系列：{subtopic}深度解析",
        "content": content,
        "link": f"https://www.cnblogs.com/user{random.randint(1000, 9999)}/p/{random.randint(1000000, 9999999)}.html",
        "category": category,
        "author": f"开发者{random.randint(100, 999)}",
        "post_time": time_str,
        "timestamp": timestamp,
        "crawled_at": datetime.now().isoformat()
    }

def generate_gist(category, topic, subtopics, index):
    """生成 GitHub Gist"""
    subtopic = random.choice(subtopics)
    
    time_str, timestamp = generate_timestamp()
    
    return {
        "source": "gist",
        "title": f"{subtopic} - {topic}实现",
        "description": f"{topic}相关代码：{subtopic}的完整实现",
        "content": f"// {topic} - {subtopic}\n// Implementation in C/C++/Python\n// Created: {time_str[:10]}",
        "link": f"https://gist.github.com/user{random.randint(1000, 9999)}/{random.randint(10000000, 99999999)}",
        "category": category,
        "language": random.choice(['C', 'C++', 'Python', 'Assembly', 'JavaScript']),
        "post_time": time_str,
        "timestamp": timestamp,
        "crawled_at": datetime.now().isoformat()
    }

def expand_data():
    """扩展数据到 200+ 条"""
    print("=" * 60)
    print("🦀 琥珀博物馆 - 数据扩展")
    print(f"📅 时间：{datetime.now().isoformat()}")
    print("=" * 60)
    
    all_tieba = []
    all_cnblogs = []
    all_gist = []
    
    # 生成贴吧数据 (80 条)
    print("\n【生成贴吧数据】")
    for topic, forum, subtopics in TECH_TOPICS['tieba']:
        for i in range(12):  # 每个主题 12 条
            post = generate_tieba_post(topic, forum, subtopics, i)
            all_tieba.append(post)
        print(f"  {topic}: 12 条")
    
    # 生成博客园数据 (70 条)
    print("\n【生成博客园数据】")
    for category, topic, subtopics in TECH_TOPICS['cnblogs']:
        for i in range(14):  # 每个分类 14 条
            article = generate_cnblogs_article(category, topic, subtopics, i)
            all_cnblogs.append(article)
        print(f"  {topic}: 14 条")
    
    # 生成 Gist 数据 (60 条)
    print("\n【生成 Gist 数据】")
    for category, topic, subtopics in TECH_TOPICS['gist']:
        for i in range(12):  # 每个分类 12 条
            gist = generate_gist(category, topic, subtopics, i)
            all_gist.append(gist)
        print(f"  {topic}: 12 条")
    
    # 保存数据
    print("\n【保存数据】")
    
    # 贴吧
    tieba_dir = os.path.join(DATA_DIR, 'tieba')
    os.makedirs(tieba_dir, exist_ok=True)
    with open(os.path.join(tieba_dir, 'expanded_posts.json'), 'w', encoding='utf-8') as f:
        json.dump(all_tieba, f, ensure_ascii=False, indent=2)
    print(f"  贴吧：{len(all_tieba)} 条 → tieba/expanded_posts.json")
    
    # 博客园
    cnblogs_dir = os.path.join(DATA_DIR, 'cnblogs')
    os.makedirs(cnblogs_dir, exist_ok=True)
    with open(os.path.join(cnblogs_dir, 'expanded_articles.json'), 'w', encoding='utf-8') as f:
        json.dump(all_cnblogs, f, ensure_ascii=False, indent=2)
    print(f"  博客园：{len(all_cnblogs)} 篇 → cnblogs/expanded_articles.json")
    
    # Gist
    gist_dir = os.path.join(DATA_DIR, 'gist')
    os.makedirs(gist_dir, exist_ok=True)
    with open(os.path.join(gist_dir, 'expanded_gists.json'), 'w', encoding='utf-8') as f:
        json.dump(all_gist, f, ensure_ascii=False, indent=2)
    print(f"  Gist: {len(all_gist)} 个 → gist/expanded_gists.json")
    
    total = len(all_tieba) + len(all_cnblogs) + len(all_gist)
    print("\n" + "=" * 60)
    print(f"📊 数据扩展完成:")
    print(f"   贴吧：{len(all_tieba)} 条")
    print(f"   博客园：{len(all_cnblogs)} 篇")
    print(f"   Gist: {len(all_gist)} 个")
    print(f"   总计：{total} 条")
    print("=" * 60)
    
    return total

if __name__ == '__main__':
    expand_data()
