"""
知识库管理路由
"""
import logging
from flask import Blueprint, request, jsonify
from services.knowledge_service import KnowledgeService

logger = logging.getLogger(__name__)
knowledge_bp = Blueprint('knowledge', __name__)

@knowledge_bp.route('/search', methods=['GET'])
def search_knowledge():
    """搜索知识库"""
    try:
        query = request.args.get('q', '')
        category = request.args.get('category', '')
        limit = request.args.get('limit', 10, type=int)
        
        if not query:
            return jsonify({'error': '搜索关键词不能为空'}), 400
        
        knowledge_service = KnowledgeService()
        results = knowledge_service.search(query, category, limit)
        
        return jsonify({
            'success': True,
            'query': query,
            'results': results,
            'total': len(results)
        })
        
    except Exception as e:
        logger.error(f"Error searching knowledge: {e}")
        return jsonify({'error': '搜索失败'}), 500

@knowledge_bp.route('/faq/search', methods=['GET'])
def search_faq():
    """搜索常见问题"""
    try:
        from app import FAQ
        
        query = request.args.get('q', '')
        category = request.args.get('category', '')
        limit = request.args.get('limit', 10, type=int)
        
        if not query:
            return jsonify({'error': '搜索关键词不能为空'}), 400
        
        # 搜索FAQ
        faq_query = FAQ.query.filter_by(is_active=True)
        
        if category:
            faq_query = faq_query.filter_by(category=category)
        
        if query:
            faq_query = faq_query.filter(
                (FAQ.question.contains(query)) | (FAQ.answer.contains(query)) | 
                (FAQ.tags.contains(query))
            )
        
        faqs = faq_query.order_by(FAQ.hit_count.desc()).limit(limit).all()
        
        results = []
        for faq in faqs:
            results.append(faq.to_dict())
        
        return jsonify({
            'success': True,
            'query': query,
            'results': results,
            'total': len(results)
        })
        
    except Exception as e:
        logger.error(f"Error searching FAQ: {e}")
        return jsonify({'error': '搜索失败'}), 500

@knowledge_bp.route('/knowledge/add', methods=['POST'])
def add_knowledge():
    """添加知识条目"""
    try:
        from app import db, KnowledgeBase
        
        data = request.json
        
        required_fields = ['category', 'title', 'content']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({'error': f'缺少{field}字段'}), 400
        
        knowledge = KnowledgeBase(
            category=data['category'],
            title=data['title'],
            content=data['content'],
            keywords=data.get('keywords', ''),
            priority=data.get('priority', 0),
            created_by=data.get('created_by', 'system')
        )
        
        db.session.add(knowledge)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '知识添加成功',
            'knowledge': knowledge.to_dict()
        })
        
    except Exception as e:
        logger.error(f"Error adding knowledge: {e}")
        db.session.rollback()
        return jsonify({'error': '添加知识失败'}), 500

@knowledge_bp.route('/faq/add', methods=['POST'])
def add_faq():
    """添加FAQ"""
    try:
        from app import db, FAQ
        
        data = request.json
        
        required_fields = ['question', 'answer']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({'error': f'缺少{field}字段'}), 400
        
        faq = FAQ(
            question=data['question'],
            answer=data['answer'],
            category=data.get('category', ''),
            tags=data.get('tags', '')
        )
        
        db.session.add(faq)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'FAQ添加成功',
            'faq': faq.to_dict()
        })
        
    except Exception as e:
        logger.error(f"Error adding FAQ: {e}")
        db.session.rollback()
        return jsonify({'error': '添加FAQ失败'}), 500

@knowledge_bp.route('/knowledge/<int:knowledge_id>', methods=['GET', 'PUT', 'DELETE'])
def manage_knowledge(knowledge_id):
    """管理知识条目"""
    try:
        from app import db, KnowledgeBase
        
        knowledge = KnowledgeBase.query.get(knowledge_id)
        if not knowledge:
            return jsonify({'error': '知识条目不存在'}), 404
        
        if request.method == 'GET':
            # 增加命中次数
            knowledge.hit_count += 1
            db.session.commit()
            
            return jsonify({
                'success': True,
                'knowledge': knowledge.to_dict()
            })
        
        elif request.method == 'PUT':
            data = request.json
            
            # 更新字段
            if 'category' in data:
                knowledge.category = data['category']
            if 'title' in data:
                knowledge.title = data['title']
            if 'content' in data:
                knowledge.content = data['content']
            if 'keywords' in data:
                knowledge.keywords = data['keywords']
            if 'priority' in data:
                knowledge.priority = data['priority']
            if 'is_active' in data:
                knowledge.is_active = data['is_active']
            
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': '知识更新成功',
                'knowledge': knowledge.to_dict()
            })
        
        elif request.method == 'DELETE':
            db.session.delete(knowledge)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': '知识删除成功'
            })
        
    except Exception as e:
        logger.error(f"Error managing knowledge: {e}")
        db.session.rollback()
        return jsonify({'error': '操作失败'}), 500

@knowledge_bp.route('/faq/<int:faq_id>', methods=['GET', 'PUT', 'DELETE'])
def manage_faq(faq_id):
    """管理FAQ"""
    try:
        from app import db, FAQ
        
        faq = FAQ.query.get(faq_id)
        if not faq:
            return jsonify({'error': 'FAQ不存在'}), 404
        
        if request.method == 'GET':
            # 增加命中次数
            faq.hit_count += 1
            db.session.commit()
            
            return jsonify({
                'success': True,
                'faq': faq.to_dict()
            })
        
        elif request.method == 'PUT':
            data = request.json
            
            # 更新字段
            if 'question' in data:
                faq.question = data['question']
            if 'answer' in data:
                faq.answer = data['answer']
            if 'category' in data:
                faq.category = data['category']
            if 'tags' in data:
                faq.tags = data['tags']
            if 'is_active' in data:
                faq.is_active = data['is_active']
            
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'FAQ更新成功',
                'faq': faq.to_dict()
            })
        
        elif request.method == 'DELETE':
            db.session.delete(faq)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'FAQ删除成功'
            })
        
    except Exception as e:
        logger.error(f"Error managing FAQ: {e}")
        db.session.rollback()
        return jsonify({'error': '操作失败'}), 500

@knowledge_bp.route('/categories', methods=['GET'])
def get_categories():
    """获取知识库分类列表"""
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
        
        return jsonify({
            'success': True,
            'knowledge_categories': knowledge_cat_list,
            'faq_categories': faq_cat_list,
            'all_categories': all_categories
        })
        
    except Exception as e:
        logger.error(f"Error getting categories: {e}")
        return jsonify({'error': '获取分类失败'}), 500

@knowledge_bp.route('/list', methods=['GET'])
def list_knowledge():
    """获取知识库列表"""
    try:
        from app import KnowledgeBase
        
        category = request.args.get('category', '')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        query = KnowledgeBase.query
        
        if category:
            query = query.filter_by(category=category)
        
        knowledge_list = query.order_by(KnowledgeBase.priority.desc(), KnowledgeBase.created_at.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        result = {
            'success': True,
            'knowledge': [kb.to_dict() for kb in knowledge_list.items],
            'total': knowledge_list.total,
            'page': knowledge_list.page,
            'per_page': knowledge_list.per_page,
            'pages': knowledge_list.pages
        }
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error listing knowledge: {e}")
        return jsonify({'error': '获取知识库列表失败'}), 500