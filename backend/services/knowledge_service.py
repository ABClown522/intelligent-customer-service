"""
知识库服务
"""
import logging
import re
from typing import List, Dict, Optional
from models import db, KnowledgeBase, FAQ

logger = logging.getLogger(__name__)

class KnowledgeService:
    """知识库管理服务"""
    
    def __init__(self):
        pass
    
    def search(self, query: str, category: Optional[str] = None, limit: int = 10) -> List[Dict]:
        """
        搜索知识库
        
        Args:
            query: 搜索关键词
            category: 分类筛选
            limit: 返回结果数量
            
        Returns:
            List[Dict]: 搜索结果
        """
        try:
            from app import db, KnowledgeBase
            
            # 清理搜索词
            query = query.strip()
            if not query:
                return []
            
            # 构建查询
            knowledge_query = KnowledgeBase.query.filter_by(is_active=True)
            
            if category:
                knowledge_query = knowledge_query.filter_by(category=category)
            
            # 搜索逻辑：按关键词、标题、内容匹配
            search_terms = self._extract_search_terms(query)
            
            if search_terms:
                # 构建OR条件
                conditions = []
                for term in search_terms:
                    conditions.append(KnowledgeBase.title.contains(term))
                    conditions.append(KnowledgeBase.content.contains(term))
                    if KnowledgeBase.keywords:
                        conditions.append(KnowledgeBase.keywords.contains(term))
                
                # 使用OR连接所有条件
                from sqlalchemy import or_
                knowledge_query = knowledge_query.filter(or_(*conditions))
            
            # 按优先级和相关性排序
            results = knowledge_query.order_by(
                KnowledgeBase.priority.desc(),
                KnowledgeBase.hit_count.desc()
            ).limit(limit).all()
            
            # 转换为字典格式
            knowledge_results = []
            for kb in results:
                result_dict = kb.to_dict()
                
                # 计算相关性得分
                result_dict['relevance_score'] = self._calculate_relevance_score(
                    query, kb.title, kb.content, kb.keywords
                )
                
                # 增加命中次数
                kb.hit_count += 1
                
                knowledge_results.append(result_dict)
            
            db.session.commit()
            
            return knowledge_results
            
        except Exception as e:
            logger.error(f"Error searching knowledge: {e}")
            return []
    
    def retrieve_relevant_knowledge(self, user_message: str, limit: int = 3) -> List[Dict]:
        """
        检索与用户消息相关的知识
        
        Args:
            user_message: 用户消息
            limit: 返回结果数量
            
        Returns:
            List[Dict]: 相关知识点
        """
        try:
            # 延迟导入避免循环依赖
            from app import db, KnowledgeBase, FAQ
            
            # 提取关键词
            keywords = self._extract_keywords(user_message)
            
            if not keywords:
                return []
            
            # 搜索知识库
            from sqlalchemy import or_
            
            conditions = []
            for keyword in keywords:
                conditions.append(KnowledgeBase.title.contains(keyword))
                conditions.append(KnowledgeBase.content.contains(keyword))
                if KnowledgeBase.keywords:
                    conditions.append(KnowledgeBase.keywords.contains(keyword))
            
            # 搜索FAQ
            faq_conditions = []
            for keyword in keywords:
                faq_conditions.append(FAQ.question.contains(keyword))
                faq_conditions.append(FAQ.answer.contains(keyword))
                if FAQ.tags:
                    faq_conditions.append(FAQ.tags.contains(keyword))
            
            # 查询知识库
            knowledge_results = KnowledgeBase.query.filter_by(is_active=True)\
                .filter(or_(*conditions))\
                .order_by(KnowledgeBase.priority.desc())\
                .limit(limit)\
                .all()
            
            # 查询FAQ
            faq_results = FAQ.query.filter_by(is_active=True)\
                .filter(or_(*faq_conditions))\
                .order_by(FAQ.hit_count.desc())\
                .limit(limit)\
                .all()
            
            # 合并结果
            all_results = []
            
            for kb in knowledge_results:
                result = kb.to_dict()
                result['type'] = 'knowledge'
                result['relevance_score'] = self._calculate_relevance_score(
                    user_message, kb.title, kb.content, kb.keywords
                )
                all_results.append(result)
                
                # 增加命中次数
                kb.hit_count += 1
            
            for faq in faq_results:
                result = faq.to_dict()
                result['type'] = 'faq'
                result['relevance_score'] = self._calculate_relevance_score(
                    user_message, faq.question, faq.answer, faq.tags
                )
                all_results.append(result)
                
                # 增加命中次数
                faq.hit_count += 1
            
            # 按相关性排序
            all_results.sort(key=lambda x: x['relevance_score'], reverse=True)
            
            # 取最相关的结果
            top_results = all_results[:limit]
            
            db.session.commit()
            
            return top_results
            
        except Exception as e:
            logger.error(f"Error retrieving relevant knowledge: {e}")
            return []
    
    def add_knowledge(self, category: str, title: str, content: str, 
                     keywords: str = "", priority: int = 0, created_by: str = "system") -> Optional[Dict]:
        """添加知识条目"""
        try:
            from app import db, KnowledgeBase
            
            knowledge = KnowledgeBase(
                category=category,
                title=title,
                content=content,
                keywords=keywords,
                priority=priority,
                created_by=created_by
            )
            
            db.session.add(knowledge)
            db.session.commit()
            
            return knowledge.to_dict()
            
        except Exception as e:
            logger.error(f"Error adding knowledge: {e}")
            db.session.rollback()
            return None
    
    def add_faq(self, question: str, answer: str, category: str = "", tags: str = "") -> Optional[Dict]:
        """添加FAQ"""
        try:
            from app import db, FAQ
            
            faq = FAQ(
                question=question,
                answer=answer,
                category=category,
                tags=tags
            )
            
            db.session.add(faq)
            db.session.commit()
            
            return faq.to_dict()
            
        except Exception as e:
            logger.error(f"Error adding FAQ: {e}")
            db.session.rollback()
            return None
    
    def _extract_search_terms(self, query: str) -> List[str]:
        """提取搜索关键词"""
        # 去除标点符号
        query = re.sub(r'[^\w\s\u4e00-\u9fff]', ' ', query)
        
        # 分割为单词
        words = query.split()
        
        # 过滤停用词
        stop_words = {'的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这'}
        
        filtered_words = []
        for word in words:
            word = word.strip()
            if word and word not in stop_words and len(word) > 1:
                filtered_words.append(word)
        
        return filtered_words
    
    def _extract_keywords(self, text: str) -> List[str]:
        """从文本中提取关键词"""
        # 这里可以实现更复杂的关键词提取算法
        # 目前使用简单的分词和过滤
        
        # 去除标点符号和数字
        text = re.sub(r'[^\w\s\u4e00-\u9fff]', ' ', text)
        
        # 分割为单词
        words = text.split()
        
        # 过滤停用词和短词
        stop_words = {'的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这', '吗', '呢', '啊', '哦'}
        
        keywords = []
        for word in words:
            word = word.strip()
            if word and word not in stop_words and len(word) > 1:
                keywords.append(word)
        
        # 取前5个关键词
        return keywords[:5]
    
    def _calculate_relevance_score(self, query: str, title: str, content: str, keywords: str) -> float:
        """计算相关性得分"""
        score = 0.0
        
        # 转换为小写进行比较
        query_lower = query.lower()
        title_lower = title.lower() if title else ""
        content_lower = content.lower() if content else ""
        keywords_lower = keywords.lower() if keywords else ""
        
        # 标题匹配权重最高
        if title_lower:
            for word in query_lower.split():
                if word in title_lower:
                    score += 3.0
        
        # 内容匹配权重中等
        if content_lower:
            for word in query_lower.split():
                if word in content_lower:
                    score += 1.0
        
        # 关键词匹配权重高
        if keywords_lower:
            keyword_list = [k.strip() for k in keywords_lower.split(',') if k.strip()]
            for word in query_lower.split():
                if word in keyword_list:
                    score += 2.0
        
        # 完全匹配加分
        if query_lower in title_lower:
            score += 5.0
        
        return score
    
    def get_categories(self) -> Dict:
        """获取所有分类"""
        try:
            from app import db, KnowledgeBase, FAQ
            
            # 获取知识库分类
            knowledge_categories = db.session.query(KnowledgeBase.category)\
                .distinct()\
                .filter(KnowledgeBase.category != '')\
                .order_by(KnowledgeBase.category)\
                .all()
            
            # 获取FAQ分类
            faq_categories = db.session.query(FAQ.category)\
                .distinct()\
                .filter(FAQ.category != '')\
                .order_by(FAQ.category)\
                .all()
            
            knowledge_cat_list = [cat[0] for cat in knowledge_categories]
            faq_cat_list = [cat[0] for cat in faq_categories]
            
            # 合并并去重
            all_categories = list(set(knowledge_cat_list + faq_cat_list))
            all_categories.sort()
            
            return {
                'knowledge_categories': knowledge_cat_list,
                'faq_categories': faq_cat_list,
                'all_categories': all_categories
            }
            
        except Exception as e:
            logger.error(f"Error getting categories: {e}")
            return {
                'knowledge_categories': [],
                'faq_categories': [],
                'all_categories': []
            }
    
    def get_statistics(self) -> Dict:
        """获取知识库统计信息"""
        try:
            from app import KnowledgeBase, FAQ
            
            total_knowledge = KnowledgeBase.query.count()
            active_knowledge = KnowledgeBase.query.filter_by(is_active=True).count()
            total_faq = FAQ.query.count()
            active_faq = FAQ.query.filter_by(is_active=True).count()
            
            # 热门知识（按命中次数）
            popular_knowledge = KnowledgeBase.query\
                .filter_by(is_active=True)\
                .order_by(KnowledgeBase.hit_count.desc())\
                .limit(5)\
                .all()
            
            # 热门FAQ
            popular_faq = FAQ.query\
                .filter_by(is_active=True)\
                .order_by(FAQ.hit_count.desc())\
                .limit(5)\
                .all()
            
            return {
                'total_knowledge': total_knowledge,
                'active_knowledge': active_knowledge,
                'total_faq': total_faq,
                'active_faq': active_faq,
                'popular_knowledge': [kb.to_dict() for kb in popular_knowledge],
                'popular_faq': [faq.to_dict() for faq in popular_faq]
            }
            
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return {
                'total_knowledge': 0,
                'active_knowledge': 0,
                'total_faq': 0,
                'active_faq': 0,
                'popular_knowledge': [],
                'popular_faq': []
            }