#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
琥珀博物馆 - Hugo 内容导入脚本
将策展后的 100 个展品导入为 Hugo Markdown 文件
"""

import os
import json
from datetime import datetime
from typing import Dict, List

# 配置
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ELITE_FILE = os.path.join(BASE_DIR, 'curated', 'elite_100.json')
CONTENT_DIR = os.path.join(BASE_DIR, 'site', 'content')

# 展区映射（根据关键词自动分类）
SECTION_KEYWORDS = {
    'assembly': ['汇编', 'assembly', '寄存器', '内存', '底层', 'kernel', 'driver'],
    'protocol': ['协议', 'protocol', 'TCP', '网络', 'socket', 'HTTP', '通信'],
    'hardware': ['硬件', 'hardware', '嵌入式', 'GPIO', 'FPGA', '电路', '驱动'],
    'algorithm': ['算法', 'algorithm', '数据结构', '排序', '图论', '动态规划', '数学'],
}

def determine_section(item: Dict) -> str:
    """根据内容确定展区"""
    title = item.get('title', '').lower()
    content = item.get('content', '').lower()
    description = item.get('description', '').lower()
    text = f"{title} {content} {description}"
    
    # 统计各展区关键词匹配数
    section_scores = {}
    for section, keywords in SECTION_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in text)
        section_scores[section] = score
    
    # 返回匹配最多的展区
    best_section = max(section_scores, key=section_scores.get)
    if section_scores[best_section] == 0:
        return 'algorithm'  # 默认展区
    return best_section

def create_front_matter(item: Dict, section: str) -> str:
    """生成 Hugo front matter"""
    source = item.get('source', 'unknown')
    source_map = {
        'tieba': '百度贴吧',
        'cnblogs': '博客园',
        'gist': 'GitHub Gist'
    }
    
    post_time = item.get('post_time', '')
    if post_time:
        post_time = post_time[:10]  # 只保留日期部分
    
    score = item.get('total_score', 0)
    
    front_matter = f"""---
title: "{item.get('title', 'Untitled')}"
date: {post_time or '2015-01-01'}
draft: false
section: "{section}"
source: "{source_map.get(source, source)}"
postTime: "{post_time or '未知'}"
score: {score}
link: "{item.get('link', '')}"
tags: [{", ".join(f'"{tag}"' for tag in [section, source, 'amber-museum'])}]
---
"""
    return front_matter

def create_content(item: Dict) -> str:
    """生成展品正文内容"""
    content = item.get('content', '')
    description = item.get('description', '')
    
    # 合并内容和描述
    main_content = content or description or '暂无详细内容'
    
    # 添加评分详情（如果有）
    scores = item.get('scores', {})
    if scores:
        score_details = f"""
## 📊 评分详情

| 维度 | 得分 |
|------|------|
| 技术深度 | {scores.get('technical_depth', 0)}/10 |
| 实用性 | {scores.get('practicality', 0)}/10 |
| 原创性 | {scores.get('originality', 0)}/10 |
| 影响力 | {scores.get('influence', 0)}/10 |
| 时代价值 | {scores.get('era_value', 0)}/10 |

"""
        main_content += score_details
    
    # 添加来源信息
    source_info = f"""
---
*📅 收录时间：{datetime.now().strftime('%Y-%m-%d')} | 🏛️ 琥珀博物馆 Beta*
"""
    main_content += source_info
    
    return main_content

def import_exhibits():
    """导入所有展品"""
    print("=" * 60)
    print("🦀 琥珀博物馆 - Hugo 内容导入")
    print(f"📅 时间：{datetime.now().isoformat()}")
    print("=" * 60)
    
    # 加载策展数据
    with open(ELITE_FILE, 'r', encoding='utf-8') as f:
        exhibits = json.load(f)
    
    print(f"\n[加载] 共 {len(exhibits)} 个展品")
    
    # 按展区分组统计
    section_counts = {}
    
    # 创建内容目录
    for section in SECTION_KEYWORDS.keys():
        section_dir = os.path.join(CONTENT_DIR, section)
        os.makedirs(section_dir, exist_ok=True)
        section_counts[section] = 0
    
    # 逐个导入展品
    for i, item in enumerate(exhibits, 1):
        section = determine_section(item)
        section_counts[section] += 1
        
        # 生成文件名（编号 + 标题简化）
        title = item.get('title', 'untitled')
        # 简化标题作为文件名
        safe_title = ''.join(c for c in title[:50] if c.isalnum() or c in ' -_').strip()
        safe_title = safe_title.replace(' ', '-').lower()
        filename = f"{i:03d}-{safe_title}.md"
        
        # 生成完整内容
        front_matter = create_front_matter(item, section)
        content = create_content(item)
        full_content = front_matter + content
        
        # 保存文件
        filepath = os.path.join(CONTENT_DIR, section, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(full_content)
        
        if i % 20 == 0:
            print(f"  已导入 {i}/{len(exhibits)} 个展品...")
    
    # 打印统计
    print("\n" + "=" * 60)
    print("📊 导入完成统计:")
    for section, count in sorted(section_counts.items()):
        section_name_map = {
            'assembly': '【汇编与底层逻辑】',
            'protocol': '【协议考古学】',
            'hardware': '【硬件魔改实验室】',
            'algorithm': '【野生算法集】'
        }
        print(f"   {section_name_map.get(section, section)}: {count} 个")
    print(f"   总计：{len(exhibits)} 个")
    print("=" * 60)
    
    print("\n✨ 内容导入完成！")
    print(f"📁 内容目录：{CONTENT_DIR}")
    print("\n下一步:")
    print("  1. cd site")
    print("  2. hugo server -D  # 本地预览")
    print("  3. hugo            # 生成静态文件")
    
    return len(exhibits)

if __name__ == '__main__':
    import_exhibits()
