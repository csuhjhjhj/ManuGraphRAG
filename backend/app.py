# -*- coding: utf-8 -*-
"""
工艺推荐系统 - Flask后端
轻量级版本，使用Qwen API远程调用
"""

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import jwt
import json
import os
from datetime import datetime, timedelta
from functools import wraps

# 核材料图片目录
NUCLEAR_IMAGES_DIR = os.path.abspath(os.path.join(
    os.path.dirname(__file__), 
    '..', '..', '工艺问答核相关', '书', 
    'MinerU_latex_轻水堆燃料元件_11871293_2037002463231385600', 'images'
))

# 导入自定义模块
from services.qwen_service import QwenService
from services.knowledge_graph import KnowledgeGraphService
from services.user_service import UserService

app = Flask(__name__)
cors_origins = [
    origin.strip()
    for origin in os.environ.get('CORS_ORIGINS', 'http://localhost:3001').split(',')
    if origin.strip()
]
CORS(app, resources={r"/*": {"origins": cors_origins}})

# 配置
app.config['SECRET_KEY'] = os.environ.get(
    'SECRET_KEY',
    'process-recommendation-system-dev-secret'
)

# 初始化服务 - 支持多知识库
qwen_service = QwenService()
kg_services = {
    'nuclear': KnowledgeGraphService('nuclear'),
    'rail': KnowledgeGraphService('rail')
}
current_kb = 'rail'  # 默认轨道知识库
user_service = UserService()

def get_kg_service():
    """获取当前知识库服务"""
    return kg_services.get(current_kb, kg_services['rail'])

# JWT装饰器
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            token = request.args.get('token')
        if not token:
            return jsonify({'code': 401, 'message': '缺少token'}), 401
        try:
            if token.startswith('Bearer '):
                token = token[7:]
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            current_user = data['username']
        except jwt.ExpiredSignatureError:
            return jsonify({'code': 401, 'message': 'token已过期'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'code': 401, 'message': '无效的token'}), 401
        return f(current_user, *args, **kwargs)
    return decorated


# ==================== 用户认证相关 ====================

@app.route('/api/login', methods=['POST'])
def login():
    """用户登录"""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'code': 400, 'message': '用户名和密码不能为空'})
    
    if user_service.verify_user(username, password):
        token = jwt.encode({
            'username': username,
            'exp': datetime.utcnow() + timedelta(days=7)
        }, app.config['SECRET_KEY'], algorithm='HS256')
        
        return jsonify({
            'code': 20000,
            'data': {
                'token': token
            }
        })
    else:
        return jsonify({'code': 400, 'message': '用户名或密码错误'})


@app.route('/api/register', methods=['POST'])
def register():
    """用户注册"""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    email = data.get('email', '')
    
    if not username or not password:
        return jsonify({'code': 400, 'message': '用户名和密码不能为空'})
    
    if user_service.user_exists(username):
        return jsonify({'code': 400, 'message': '用户名已存在'})
    
    if user_service.create_user(username, password, email):
        return jsonify({'code': 20000, 'message': '注册成功'})
    else:
        return jsonify({'code': 500, 'message': '注册失败'})


@app.route('/api/user/info', methods=['GET'])
@token_required
def get_user_info(current_user):
    """获取用户信息"""
    user = user_service.get_user(current_user)
    if user:
        return jsonify({
            'code': 20000,
            'data': {
                'name': user['username'],
                'avatar': user.get('avatar', 'https://wpimg.wallstcn.com/f778738c-e4f8-4870-b634-56703b4acafe.gif'),
                'roles': user.get('roles', ['user']),
                'introduction': user.get('introduction', '工艺推荐系统用户')
            }
        })
    return jsonify({'code': 404, 'message': '用户不存在'})


@app.route('/api/user/logout', methods=['POST'])
def logout():
    """用户登出"""
    return jsonify({'code': 20000, 'message': '登出成功'})


# ==================== 工艺问答相关 ====================

@app.route('/api/chat', methods=['POST'])
@token_required
def process_chat(current_user):
    """工艺问答接口"""
    data = request.get_json()
    question = data.get('question', '')
    history = data.get('history', [])
    
    if not question:
        return jsonify({'code': 400, 'message': '问题不能为空'})
    
    # 先从知识图谱搜索相关知识
    kg_service = get_kg_service()
    related_knowledge = kg_service.search_knowledge(question)
    
    # 搜索相关图片（仅核材料知识库）
    related_images = kg_service.search_images(question, limit=5)
    
    # 调用Qwen API生成回答
    answer = qwen_service.chat(question, history, related_knowledge)
    
    return jsonify({
        'code': 20000,
        'data': {
            'answer': answer,
            'relatedKnowledge': related_knowledge[:5] if related_knowledge else [],
            'relatedImages': related_images
        }
    })


@app.route('/api/chat/stream', methods=['POST'])
@token_required
def process_chat_stream(current_user):
    """工艺问答流式接口"""
    data = request.get_json()
    question = data.get('question', '')
    history = data.get('history', [])
    
    if not question:
        return jsonify({'code': 400, 'message': '问题不能为空'})
    
    related_knowledge = get_kg_service().search_knowledge(question)
    
    def generate():
        for chunk in qwen_service.chat_stream(question, history, related_knowledge):
            yield f"data: {json.dumps({'content': chunk}, ensure_ascii=False)}\n\n"
        yield "data: [DONE]\n\n"
    
    return app.response_class(generate(), mimetype='text/event-stream')


# ==================== 工艺推荐相关 ====================

@app.route('/api/recommend', methods=['POST'])
@token_required
def get_recommendation(current_user):
    """工艺推荐接口"""
    data = request.get_json()
    query = data.get('query', '')
    rec_type = data.get('type', 'process')  # process, material, equipment
    
    if not query:
        return jsonify({'code': 400, 'message': '查询内容不能为空'})
    
    # 从知识图谱获取推荐
    recommendations = get_kg_service().get_recommendations(query, rec_type)
    
    # 使用Qwen增强推荐结果
    enhanced_recommendations = qwen_service.enhance_recommendations(query, recommendations)
    
    return jsonify({
        'code': 20000,
        'data': {
            'recommendations': enhanced_recommendations
        }
    })


@app.route('/api/recommend/related', methods=['GET'])
@token_required
def get_related_processes(current_user):
    """获取相关工艺"""
    entity = request.args.get('entity', '')
    
    if not entity:
        return jsonify({'code': 400, 'message': '实体名称不能为空'})
    
    related = get_kg_service().get_related_entities(entity)
    
    return jsonify({
        'code': 20000,
        'data': {
            'related': related
        }
    })


# ==================== 知识图谱相关 ====================

@app.route('/api/kg/graph', methods=['POST'])
@token_required
def get_knowledge_graph(current_user):
    """获取知识图谱数据"""
    data = request.get_json()
    node_name = data.get('node', '')
    hop = data.get('hop', 1)
    limit = data.get('limit', 200)  # 前端可控制节点数量
    
    if node_name:
        graph_data = get_kg_service().get_subgraph(node_name, hop)
    else:
        graph_data = get_kg_service().get_global_graph(limit=limit)
    
    return jsonify({
        'code': 20000,
        'data': graph_data
    })


@app.route('/api/kg/search', methods=['GET'])
@token_required
def search_knowledge_graph(current_user):
    """搜索知识图谱"""
    keyword = request.args.get('keyword', '')
    
    if not keyword:
        return jsonify({'code': 400, 'message': '关键词不能为空'})
    
    results = get_kg_service().search_nodes(keyword)
    
    return jsonify({
        'code': 20000,
        'data': {
            'nodes': results
        }
    })


@app.route('/api/kg/statistics', methods=['GET'])
@token_required
def get_kg_statistics(current_user):
    """获取知识图谱统计信息"""
    stats = get_kg_service().get_statistics()
    
    return jsonify({
        'code': 20000,
        'data': stats
    })


@app.route('/api/kg/tree', methods=['GET'])
@token_required
def get_kg_tree(current_user):
    """获取知识图谱树形结构"""
    tree_data = get_kg_service().get_tree_structure()
    
    return jsonify({
        'code': 20000,
        'data': tree_data
    })


# ==================== 实体抽取相关 ====================

@app.route('/api/extract', methods=['POST'])
@token_required
def extract_entities(current_user):
    """实体抽取接口"""
    data = request.get_json()
    text = data.get('text', '')
    
    if not text:
        return jsonify({'code': 400, 'message': '文本内容不能为空'})
    
    # 使用Qwen进行实体抽取
    entities = qwen_service.extract_entities(text)
    
    return jsonify({
        'code': 20000,
        'data': {
            'entities': entities
        }
    })


@app.route('/api/extract/relations', methods=['POST'])
@token_required
def extract_relations(current_user):
    """关系抽取接口"""
    data = request.get_json()
    text = data.get('text', '')
    
    if not text:
        return jsonify({'code': 400, 'message': '文本内容不能为空'})
    
    # 使用Qwen进行关系抽取
    result = qwen_service.extract_relations(text)
    
    return jsonify({
        'code': 20000,
        'data': result
    })


@app.route('/api/extract/save', methods=['POST'])
@token_required
def save_extracted_knowledge(current_user):
    """保存抽取的知识到知识库"""
    data = request.get_json()
    triples = data.get('triples', [])
    
    if not triples:
        return jsonify({'code': 400, 'message': '没有要保存的知识'})
    
    # 保存到知识图谱
    saved_count, skipped_count = get_kg_service().add_triples(triples)
    
    return jsonify({
        'code': 20000,
        'data': {
            'saved': saved_count,
            'skipped': skipped_count
        },
        'message': f'成功保存 {saved_count} 条知识，跳过 {skipped_count} 条重复知识'
    })


# ==================== 首页数据 ====================

@app.route('/api/dashboard/stats', methods=['GET'])
@token_required
def get_dashboard_stats(current_user):
    """获取首页统计数据"""
    stats = get_kg_service().get_statistics()
    
    return jsonify({
        'code': 20000,
        'data': {
            'totalEntities': stats.get('total_nodes', 0),
            'totalRelations': stats.get('total_relations', 0),
            'totalCategories': stats.get('total_categories', 0),
            'recentQueries': 0
        }
    })


# ==================== 知识库切换 ====================

@app.route('/api/kb/list', methods=['GET'])
def get_knowledge_bases():
    """获取可用知识库列表"""
    return jsonify({
        'code': 20000,
        'data': {
            'knowledgeBases': KnowledgeGraphService.get_available_kbs(),
            'current': current_kb
        }
    })


@app.route('/api/kb/switch', methods=['POST'])
@token_required
def switch_knowledge_base(current_user):
    """切换知识库"""
    global current_kb
    data = request.get_json()
    kb_type = data.get('type', '')
    
    if kb_type not in kg_services:
        return jsonify({'code': 400, 'message': f'无效的知识库类型: {kb_type}'})
    
    current_kb = kb_type
    kb_info = get_kg_service().get_current_kb_info()
    
    return jsonify({
        'code': 20000,
        'data': kb_info,
        'message': f'已切换到: {kb_info["name"]}'
    })


@app.route('/api/kb/info', methods=['GET'])
@token_required
def get_current_kb_info(current_user):
    """获取当前知识库信息"""
    return jsonify({
        'code': 20000,
        'data': get_kg_service().get_current_kb_info()
    })


@app.route('/')
def index():
    """首页"""
    return jsonify({
        'code': 20000,
        'message': '工艺知识问答系统 - 支持核材料/轨道车辆双知识库',
        'version': '2.0.0',
        'knowledgeBases': ['nuclear', 'rail']
    })


@app.route('/api/images/<path:filename>')
def serve_nuclear_image(filename):
    """提供核材料图片服务"""
    if os.path.exists(NUCLEAR_IMAGES_DIR):
        return send_from_directory(NUCLEAR_IMAGES_DIR, filename)
    return jsonify({'code': 404, 'message': '图片不存在'}), 404


if __name__ == '__main__':
    print(f"核材料图片目录: {NUCLEAR_IMAGES_DIR}")
    print(f"图片目录存在: {os.path.exists(NUCLEAR_IMAGES_DIR)}")
    app.run(host='0.0.0.0', port=5002, debug=True)
