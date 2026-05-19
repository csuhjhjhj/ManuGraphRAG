# -*- coding: utf-8 -*-
"""
知识图谱服务 - 支持多知识库（核知识/轨道知识）
"""

import os
import json
from typing import List, Dict, Optional
from collections import defaultdict

class KnowledgeGraphService:
    """知识图谱服务类 - 支持多知识库"""
    
    # 知识库配置
    KNOWLEDGE_BASES = {
        'nuclear': {
            'name': '核材料知识库',
            'file': 'nuclear_knowledge.json',
            'images_file': 'nuclear_images.json',
            'description': '核燃料元件、核材料制造工艺相关知识'
        },
        'rail': {
            'name': '轨道车辆知识库', 
            'file': 'rail_knowledge.json',
            'images_file': None,
            'description': '轨道车辆制造工艺相关知识'
        }
    }
    
    def __init__(self, kb_type: str = 'rail'):
        self.kb_type = kb_type
        self.data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
        self.triples = []
        self.images = []  # 图片关联数据
        self.entities = set()
        self.predicates = set()
        self.subject_index = defaultdict(list)
        self.object_index = defaultdict(list)
        self.predicate_index = defaultdict(list)
        self._load_data()
        self._load_images()
    
    def _load_images(self):
        """加载图片关联数据"""
        try:
            kb_config = self.KNOWLEDGE_BASES.get(self.kb_type, {})
            images_file = kb_config.get('images_file')
            
            if images_file:
                images_path = os.path.join(self.data_dir, images_file)
                if os.path.exists(images_path):
                    with open(images_path, 'r', encoding='utf-8') as f:
                        self.images = json.load(f)
                    print(f"[{kb_config.get('name')}] 加载图片关联: {len(self.images)} 条")
                else:
                    self.images = []
            else:
                self.images = []
        except Exception as e:
            print(f"加载图片数据失败: {e}")
            self.images = []
    
    def search_images(self, query: str, limit: int = 5) -> List[Dict]:
        """搜索相关图片"""
        if not self.images:
            return []
        
        results = []
        query_lower = query.lower()
        
        for img in self.images:
            score = 0
            caption = img.get('caption', '') or ''
            content = img.get('related_content', '') or ''
            subjects = img.get('related_subjects', []) or []
            
            # 匹配caption
            if query_lower in caption.lower():
                score += 3
            # 匹配related_content
            if query_lower in content.lower():
                score += 2
            # 匹配related_subjects
            for s in subjects:
                if query_lower in s.lower():
                    score += 2
            # 部分字符匹配
            for char in query:
                if char in caption or char in content:
                    score += 0.3
            
            if score > 0:
                results.append({**img, 'score': score})
        
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:limit]
    
    def switch_knowledge_base(self, kb_type: str):
        """切换知识库"""
        if kb_type in self.KNOWLEDGE_BASES:
            self.kb_type = kb_type
            self.triples = []
            self.images = []
            self.entities = set()
            self.predicates = set()
            self.subject_index = defaultdict(list)
            self.object_index = defaultdict(list)
            self.predicate_index = defaultdict(list)
            self._load_data()
            self._load_images()
            return True
        return False
    
    def get_current_kb_info(self) -> Dict:
        """获取当前知识库信息"""
        kb_info = self.KNOWLEDGE_BASES.get(self.kb_type, {})
        return {
            'type': self.kb_type,
            'name': kb_info.get('name', '未知'),
            'description': kb_info.get('description', ''),
            'total_triples': len(self.triples),
            'total_entities': len(self.entities)
        }
    
    @classmethod
    def get_available_kbs(cls) -> List[Dict]:
        """获取所有可用知识库"""
        return [
            {'type': k, 'name': v['name'], 'description': v['description']}
            for k, v in cls.KNOWLEDGE_BASES.items()
        ]
    
    def _load_data(self):
        """加载知识数据"""
        try:
            kb_config = self.KNOWLEDGE_BASES.get(self.kb_type, {})
            data_file = kb_config.get('file', 'knowledge.json')
            data_path = os.path.join(self.data_dir, data_file)
            
            if os.path.exists(data_path):
                with open(data_path, 'r', encoding='utf-8') as f:
                    self.triples = json.load(f)
            else:
                print(f"知识库文件不存在: {data_path}")
                self.triples = []
            
            # 构建索引
            self._build_index()
            kb_name = kb_config.get('name', self.kb_type)
            print(f"[{kb_name}] 加载完成: {len(self.triples)} 条三元组, {len(self.entities)} 个实体")
            
        except Exception as e:
            print(f"加载知识数据失败: {e}")
            self.triples = []
    
    def _build_index(self):
        """构建索引"""
        for i, triple in enumerate(self.triples):
            subject = triple.get('subject', '')
            predicate = triple.get('predicate', '')
            obj = triple.get('object', '')
            
            self.entities.add(subject)
            self.entities.add(obj)
            self.predicates.add(predicate)
            
            self.subject_index[subject].append(i)
            self.object_index[obj].append(i)
            self.predicate_index[predicate].append(i)
    
    def search_knowledge(self, query: str, limit: int = 20) -> List[Dict]:
        """搜索相关知识"""
        results = []
        query_lower = query.lower()
        
        # 在三元组中搜索
        for triple in self.triples:
            subject = triple.get('subject', '')
            predicate = triple.get('predicate', '')
            obj = triple.get('object', '')
            
            # 计算相关性分数
            score = 0
            if query_lower in subject.lower():
                score += 3
            if query_lower in obj.lower():
                score += 2
            
            # 部分匹配
            for char in query:
                if char in subject:
                    score += 0.5
                if char in obj:
                    score += 0.3
            
            if score > 0:
                results.append({
                    'subject': subject,
                    'predicate': predicate,
                    'object': obj,
                    'score': score
                })
        
        # 按分数排序
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:limit]
    
    def search_nodes(self, keyword: str, limit: int = 50) -> List[Dict]:
        """搜索节点"""
        results = []
        keyword_lower = keyword.lower()
        
        for entity in self.entities:
            if keyword_lower in entity.lower():
                # 获取该实体相关的三元组数量
                count = len(self.subject_index.get(entity, [])) + len(self.object_index.get(entity, []))
                results.append({
                    'name': entity,
                    'count': count
                })
        
        results.sort(key=lambda x: x['count'], reverse=True)
        return results[:limit]
    
    def get_related_entities(self, entity: str, limit: int = 20) -> List[Dict]:
        """获取相关实体"""
        related = []
        
        # 作为主体的关系
        for idx in self.subject_index.get(entity, []):
            triple = self.triples[idx]
            related.append({
                'entity': triple['object'],
                'relation': triple['predicate'],
                'direction': 'out'
            })
        
        # 作为客体的关系
        for idx in self.object_index.get(entity, []):
            triple = self.triples[idx]
            related.append({
                'entity': triple['subject'],
                'relation': triple['predicate'],
                'direction': 'in'
            })
        
        return related[:limit]
    
    def get_recommendations(self, query: str, rec_type: str = 'process') -> List[Dict]:
        """获取推荐"""
        results = []
        
        # 搜索相关知识
        knowledge = self.search_knowledge(query, limit=30)
        
        # 根据类型筛选
        type_predicates = {
            'process': ['工艺方法', '操作方法', '加工方法', '制造工艺'],
            'material': ['适用材料', '材料', '材料要求'],
            'equipment': ['设备', '工具', '装置'],
            'definition': ['定义', '概念', '描述'],
            'structure': ['结构组成', '组成', '结构']
        }
        
        target_predicates = type_predicates.get(rec_type, [])
        
        for k in knowledge:
            # 如果有特定类型要求，进行筛选
            if target_predicates:
                if any(p in k['predicate'] for p in target_predicates):
                    results.append(k)
            else:
                results.append(k)
        
        # 如果结果太少，返回所有搜索结果
        if len(results) < 5:
            results = knowledge
        
        return results[:20]
    
    def get_subgraph(self, node_name: str, hop: int = 1) -> Dict:
        """获取子图"""
        nodes = []
        links = []
        visited_nodes = set()
        visited_links = set()
        
        def add_node(name: str, category: int = 0):
            if name not in visited_nodes:
                visited_nodes.add(name)
                nodes.append({
                    'id': name,
                    'name': name,
                    'category': category,
                    'symbolSize': 30 if name == node_name else 20
                })
        
        def add_link(source: str, target: str, relation: str):
            link_key = f"{source}-{relation}-{target}"
            if link_key not in visited_links:
                visited_links.add(link_key)
                links.append({
                    'source': source,
                    'target': target,
                    'name': relation
                })
        
        def expand_node(name: str, current_hop: int):
            if current_hop > hop:
                return
            
            add_node(name, 0 if current_hop == 0 else current_hop)
            
            # 作为主体
            for idx in self.subject_index.get(name, []):
                triple = self.triples[idx]
                target = triple['object']
                add_node(target, current_hop + 1)
                add_link(name, target, triple['predicate'])
                if current_hop + 1 < hop:
                    expand_node(target, current_hop + 1)
            
            # 作为客体
            for idx in self.object_index.get(name, []):
                triple = self.triples[idx]
                source = triple['subject']
                add_node(source, current_hop + 1)
                add_link(source, name, triple['predicate'])
                if current_hop + 1 < hop:
                    expand_node(source, current_hop + 1)
        
        expand_node(node_name, 0)
        
        # 生成分类
        categories = [
            {'name': '中心节点'},
            {'name': '一阶邻居'},
            {'name': '二阶邻居'},
            {'name': '三阶邻居'}
        ]
        
        return {
            'nodes': nodes,
            'links': links,
            'categories': categories
        }
    
    def get_global_graph(self, limit: int = 1000) -> Dict:
        """获取全局图谱（可展示全部节点）"""
        nodes = []
        links = []
        node_count = defaultdict(int)
        
        # 统计每个实体出现的次数
        for triple in self.triples:
            node_count[triple['subject']] += 1
            node_count[triple['object']] += 1
        
        # 选择出现次数最多的节点
        top_entities = sorted(node_count.items(), key=lambda x: x[1], reverse=True)[:limit]
        top_entity_set = set(e[0] for e in top_entities)
        
        # 根据出现次数分配类别
        categories = [
            {'name': '高频实体'},
            {'name': '中频实体'},
            {'name': '低频实体'}
        ]
        
        max_count = top_entities[0][1] if top_entities else 1
        
        for entity, count in top_entities:
            ratio = count / max_count
            if ratio > 0.5:
                category = 0
            elif ratio > 0.2:
                category = 1
            else:
                category = 2
            
            nodes.append({
                'id': entity,
                'name': entity,
                'category': category,
                'symbolSize': max(15, min(50, count * 3))
            })
        
        # 添加边
        for triple in self.triples:
            if triple['subject'] in top_entity_set and triple['object'] in top_entity_set:
                links.append({
                    'source': triple['subject'],
                    'target': triple['object'],
                    'name': triple['predicate']
                })
        
        return {
            'nodes': nodes,
            'links': links,
            'categories': categories
        }
    
    def get_statistics(self) -> Dict:
        """获取统计信息"""
        predicate_count = defaultdict(int)
        for triple in self.triples:
            predicate_count[triple['predicate']] += 1
        
        return {
            'total_nodes': len(self.entities),
            'total_relations': len(self.triples),
            'total_categories': len(self.predicates),
            'predicates': [
                {'name': k, 'count': v}
                for k, v in sorted(predicate_count.items(), key=lambda x: x[1], reverse=True)
            ]
        }
    
    def get_tree_structure(self) -> List[Dict]:
        """获取树形结构"""
        # 找出所有唯一的主体
        subjects = defaultdict(list)
        
        for triple in self.triples:
            subjects[triple['subject']].append({
                'predicate': triple['predicate'],
                'object': triple['object']
            })
        
        # 构建树形结构
        tree = []
        for subject, relations in list(subjects.items())[:50]:  # 限制数量
            children = []
            for rel in relations[:10]:  # 每个主体最多10个子节点
                children.append({
                    'label': f"{rel['predicate']}: {rel['object'][:50]}",
                    'value': rel['object']
                })
            
            tree.append({
                'label': subject,
                'value': subject,
                'children': children
            })
        
        return tree
    
    def add_triples(self, triples: list) -> tuple:
        """批量添加三元组，返回(保存数量, 跳过数量)"""
        saved_count = 0
        skipped_count = 0
        
        for triple in triples:
            subject = triple.get('subject', '')
            predicate = triple.get('predicate', '')
            obj = triple.get('object', '')
            
            if not subject or not predicate or not obj:
                skipped_count += 1
                continue
            
            # 检查是否已存在
            exists = False
            for t in self.triples:
                if t['subject'] == subject and t['predicate'] == predicate and t['object'] == obj:
                    exists = True
                    break
            
            if exists:
                skipped_count += 1
                continue
            
            # 添加新三元组
            new_triple = {'subject': subject, 'predicate': predicate, 'object': obj}
            self.triples.append(new_triple)
            
            # 更新索引
            idx = len(self.triples) - 1
            self.entities.add(subject)
            self.entities.add(obj)
            self.predicates.add(predicate)
            self.subject_index[subject].append(idx)
            self.object_index[obj].append(idx)
            self.predicate_index[predicate].append(idx)
            saved_count += 1
        
        # 保存到文件
        if saved_count > 0:
            self._save_data()
        
        return saved_count, skipped_count
    
    def add_triple(self, subject: str, predicate: str, obj: str) -> bool:
        """添加三元组"""
        try:
            new_triple = {
                'subject': subject,
                'predicate': predicate,
                'object': obj
            }
            self.triples.append(new_triple)
            
            # 更新索引
            idx = len(self.triples) - 1
            self.entities.add(subject)
            self.entities.add(obj)
            self.predicates.add(predicate)
            self.subject_index[subject].append(idx)
            self.object_index[obj].append(idx)
            self.predicate_index[predicate].append(idx)
            
            # 保存到文件
            self._save_data()
            return True
        except Exception as e:
            print(f"添加三元组失败: {e}")
            return False
    
    def _save_data(self):
        """保存数据到文件"""
        try:
            os.makedirs(os.path.dirname(self.data_path), exist_ok=True)
            with open(self.data_path, 'w', encoding='utf-8') as f:
                json.dump(self.triples, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存数据失败: {e}")
