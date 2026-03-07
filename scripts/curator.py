#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
琥珀博物馆 - AI 策展脚本
功能：对抓取的内容进行 AI 评分和筛选
"""

import os
import json
from datetime import datetime
from typing import List, Dict, Any

# 配置
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
CURATED_DIR = os.path.join(BASE_DIR, 'curated')

# 5 维度评分权重
SCORING_WEIGHTS = {
    'technical_depth': 0.30,    # 技术深度 30%
    'practicality': 0.25,       # 实用性 25%
    'originality': 0.20,        # 原创性 20%
    'influence': 0.15,          # 影响力 15%
    'era_value': 0.10           # 时代价值 10%
}


class AmberCurator:
    """琥珀策展人 - AI 评分和筛选"""
    
    def __init__(self):
        self.candidates = []
        self.scored_items = []
    
    def load_data(self, data_dir: str = None) -> List[Dict]:
        """加载所有抓取的数据"""
        data_dir = data_dir or DATA_DIR
        all_items = []
        
        # 遍历所有数据源
        for source in ['tieba', 'cnblogs', 'gist']:
            source_dir = os.path.join(data_dir, source)
            if not os.path.exists(source_dir):
                continue
            
            for filename in os.listdir(source_dir):
                if not filename.endswith('.json'):
                    continue
                
                filepath = os.path.join(source_dir, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        items = json.load(f)
                        all_items.extend(items)
                        print(f"[加载] {source}/{filename}: {len(items)} 条")
                except Exception as e:
                    print(f"[错误] 加载 {filepath} 失败：{e}")
        
        self.candidates = all_items
        print(f"\n[总计] 加载 {len(all_items)} 条候选内容")
        return all_items
    
    def score_item(self, item: Dict) -> Dict[str, Any]:
        """
        对单个内容进行 5 维度评分
        
        评分标准：
        1. 技术深度 (30%): 是否涉及底层原理、核心算法、系统架构
        2. 实用性 (25%): 是否有实际代码、可复用的解决方案
        3. 原创性 (20%): 是否有独特见解、创新方法
        4. 影响力 (15%): 点赞数、评论数、被引用情况
        5. 时代价值 (10%): 技术在 2026 年的参考价值（怀旧/对比/基础）
        """
        
        # 基于规则的初步评分（后续可用 AI 优化）
        title = item.get('title', '').lower()
        content = item.get('content', '') + item.get('description', '')
        source = item.get('source', '')
        
        scores = {}
        
        # 1. 技术深度 (30%)
        depth_keywords = [
            '源码分析', '原理', '实现', '底层', '内核', '汇编',
            '算法', '架构', '设计', '优化', '性能', '机制',
            'source', 'kernel', 'assembly', 'algorithm', 'memory', 'tcp'
        ]
        depth_count = sum(1 for kw in depth_keywords if kw in title or kw in content)
        scores['technical_depth'] = min(10, max(5, depth_count * 1.5))  # 基础分 5 分
        
        # 2. 实用性 (25%)
        practical_keywords = [
            '代码', '实现', '示例', '教程', '笔记', '技巧',
            '使用', '方法', '步骤', '完整', '附源码',
            'code', 'implementation', 'example', 'tutorial'
        ]
        practical_count = sum(1 for kw in practical_keywords if kw in title or kw in content)
        scores['practicality'] = min(10, max(5, practical_count * 1.5))
        
        # 3. 原创性 (20%)
        original_keywords = [
            '原创', '手写', '自制', '理解', '心得', '思考',
            '分析', '探索', '研究', '实践', '深入', '详解',
            'analysis', 'deep', 'understanding'
        ]
        original_count = sum(1 for kw in original_keywords if kw in title or kw in content)
        scores['originality'] = min(10, max(5, original_count * 1.5))
        
        # 4. 影响力 (15%) - 基于来源和标题吸引力
        # 简化处理：根据内容长度和关键词判断
        if len(content) > 200:
            scores['influence'] = 8
        elif len(content) > 100:
            scores['influence'] = 6
        else:
            scores['influence'] = 5
        
        # 5. 时代价值 (10%) - 2015 年前的内容都有怀旧价值
        post_time = item.get('post_time', '')
        if post_time:
            try:
                year = int(post_time[:4])
                if year <= 2012:
                    scores['era_value'] = 10  # 更早期的内容更珍贵
                elif year <= 2014:
                    scores['era_value'] = 9
                else:
                    scores['era_value'] = 8
            except:
                scores['era_value'] = 7
        else:
            scores['era_value'] = 7
        
        # 计算加权总分
        total_score = sum(
            scores[dim] * weight 
            for dim, weight in SCORING_WEIGHTS.items()
        )
        
        # 判断是否为"精英技术感"
        is_elite = total_score >= 6.5 and scores['technical_depth'] >= 5
        
        return {
            **item,
            'scores': scores,
            'total_score': round(total_score, 2),
            'is_elite': is_elite,
            'curated_at': datetime.now().isoformat()
        }
    
    def score_all(self) -> List[Dict]:
        """对所有候选内容评分"""
        print("\n[评分] 开始对候选内容评分...")
        
        self.scored_items = []
        for item in self.candidates:
            scored = self.score_item(item)
            self.scored_items.append(scored)
        
        # 按总分排序
        self.scored_items.sort(key=lambda x: x['total_score'], reverse=True)
        
        print(f"[完成] 已评分 {len(self.scored_items)} 条内容")
        return self.scored_items
    
    def get_statistics(self) -> Dict:
        """获取评分统计"""
        if not self.scored_items:
            return {}
        
        scores = [item['total_score'] for item in self.scored_items]
        elite_count = sum(1 for item in self.scored_items if item['is_elite'])
        
        return {
            'total_items': len(self.scored_items),
            'elite_items': elite_count,
            'elite_ratio': round(elite_count / len(self.scored_items) * 100, 2),
            'avg_score': round(sum(scores) / len(scores), 2),
            'max_score': max(scores),
            'min_score': min(scores),
            'score_distribution': {
                '9-10': sum(1 for s in scores if s >= 9),
                '8-9': sum(1 for s in scores if 8 <= s < 9),
                '7-8': sum(1 for s in scores if 7 <= s < 8),
                '6-7': sum(1 for s in scores if 6 <= s < 7),
                'below_6': sum(1 for s in scores if s < 6)
            }
        }
    
    def save_results(self, output_dir: str = None):
        """保存策展结果"""
        output_dir = output_dir or CURATED_DIR
        os.makedirs(output_dir, exist_ok=True)
        
        # 保存所有评分结果
        all_output = os.path.join(output_dir, 'all_scored.json')
        with open(all_output, 'w', encoding='utf-8') as f:
            json.dump(self.scored_items, f, ensure_ascii=False, indent=2)
        print(f"\n[保存] 所有评分结果 -> {all_output}")
        
        # 保存精英内容 (前 100 个，按分数排序)
        # 取前 100 个最高分的项目（不再强制要求 is_elite=true，确保有 100 个展品）
        elite_items = self.scored_items[:100]
        elite_output = os.path.join(output_dir, 'elite_100.json')
        with open(elite_output, 'w', encoding='utf-8') as f:
            json.dump(elite_items, f, ensure_ascii=False, indent=2)
        print(f"[保存] 精英展品 (前 100 个) -> {elite_output}")
        print(f"🎯 最终筛选出 {len(elite_items)} 个展品（最低分：{elite_items[-1]['total_score'] if elite_items else 'N/A'}）")
        
        # 保存统计信息
        stats = self.get_statistics()
        stats_output = os.path.join(output_dir, 'statistics.json')
        with open(stats_output, 'w', encoding='utf-8') as f:
            json.dump(stats, f, ensure_ascii=False, indent=2)
        print(f"[保存] 统计信息 -> {stats_output}")
        
        return elite_items


def main():
    """主函数"""
    print("=" * 60)
    print("🦀 琥珀博物馆 - AI 策展启动")
    print(f"📅 时间：{datetime.now().isoformat()}")
    print("=" * 60)
    
    curator = AmberCurator()
    
    # 加载数据
    curator.load_data()
    
    if not curator.candidates:
        print("\n[警告] 没有加载到任何数据，请先运行爬虫脚本")
        return
    
    # 评分
    curator.score_all()
    
    # 统计
    stats = curator.get_statistics()
    print("\n" + "=" * 60)
    print("📊 评分统计:")
    print(f"   候选总数：{stats['total_items']} 条")
    print(f"   精英内容：{stats['elite_items']} 条 ({stats['elite_ratio']}%)")
    print(f"   平均分数：{stats['avg_score']} / 10")
    print(f"   最高分数：{stats['max_score']} / 10")
    print(f"   最低分数：{stats['min_score']} / 10")
    print("\n   分数分布:")
    for range_name, count in stats['score_distribution'].items():
        print(f"     {range_name} 分：{count} 条")
    print("=" * 60)
    
    # 保存结果
    elite_items = curator.save_results()
    
    print(f"\n🎯 最终筛选出 {len(elite_items)} 个精英展品")
    print("✨ 策展完成！")
    
    return elite_items


if __name__ == '__main__':
    main()
