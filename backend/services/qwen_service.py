# -*- coding: utf-8 -*-
"""
Qwen大模型服务 - 远程API调用
支持阿里云DashScope API (OpenAI兼容模式)
"""

import os
import json
import requests
from typing import List, Dict, Generator

class QwenService:
    """Qwen大模型服务类"""
    
    def __init__(self):
        # 阿里云DashScope API配置 (OpenAI兼容模式)
        self.api_key = os.environ.get('DASHSCOPE_API_KEY', '')
        self.api_url = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
        self.model = os.environ.get('QWEN_MODEL', 'qwen-turbo')  # 可选: qwen-turbo, qwen-plus, qwen-max
        
    def _build_prompt(self, question: str, history: List[Dict], knowledge: List[Dict] = None) -> List[Dict]:
        """构建对话提示"""
        system_prompt = """你是一位轨道车辆制造工艺领域的专家助手。你的职责是：
1. 回答用户关于轨道车辆制造工艺的问题
2. 提供专业、准确的工艺知识和建议
3. 如果有相关知识库信息，优先基于知识库回答
4. 回答要条理清晰，易于理解
5. 如果不确定答案，请诚实告知用户"""

        messages = [{"role": "system", "content": system_prompt}]
        
        # 添加历史对话
        for h in history[-6:]:  # 只保留最近6轮对话
            messages.append({"role": h.get("role", "user"), "content": h.get("content", "")})
        
        # 构建当前问题
        current_content = question
        if knowledge:
            knowledge_text = "\n".join([
                f"- {k.get('subject', '')}: {k.get('predicate', '')} -> {k.get('object', '')}"
                for k in knowledge[:10]
            ])
            current_content = f"""【相关知识】：
{knowledge_text}

【用户问题】：{question}

请基于上述知识回答用户问题，如果知识库中没有相关信息，请基于你的专业知识回答。"""
        
        messages.append({"role": "user", "content": current_content})
        return messages
    
    def chat(self, question: str, history: List[Dict] = None, knowledge: List[Dict] = None) -> str:
        """同步对话接口"""
        if history is None:
            history = []
        
        messages = self._build_prompt(question, history, knowledge)
        
        # 如果没有配置API Key，使用模拟回复
        if not self.api_key:
            return self._mock_response(question, knowledge)
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # OpenAI兼容模式格式
            payload = {
                "model": self.model,
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 2000
            }
            
            response = requests.post(self.api_url, headers=headers, json=payload, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                return result.get("choices", [{}])[0].get("message", {}).get("content", "抱歉，无法生成回答。")
            else:
                print(f"API Error: {response.status_code} - {response.text}")
                return self._mock_response(question, knowledge)
                
        except Exception as e:
            print(f"API Exception: {str(e)}")
            return self._mock_response(question, knowledge)
    
    def chat_stream(self, question: str, history: List[Dict] = None, knowledge: List[Dict] = None) -> Generator[str, None, None]:
        """流式对话接口"""
        if history is None:
            history = []
            
        messages = self._build_prompt(question, history, knowledge)
        
        # 如果没有配置API Key，使用模拟流式回复
        if not self.api_key:
            response = self._mock_response(question, knowledge)
            for char in response:
                yield char
            return
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # OpenAI兼容模式流式格式
            payload = {
                "model": self.model,
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 2000,
                "stream": True
            }
            
            response = requests.post(self.api_url, headers=headers, json=payload, stream=True, timeout=60)
            
            for line in response.iter_lines():
                if line:
                    line = line.decode('utf-8')
                    if line.startswith('data:'):
                        data_str = line[5:].strip()
                        if data_str == '[DONE]':
                            break
                        try:
                            data = json.loads(data_str)
                            delta = data.get("choices", [{}])[0].get("delta", {})
                            text = delta.get("content", "")
                            if text:
                                yield text
                        except:
                            pass
                            
        except Exception as e:
            yield f"服务异常: {str(e)}"
    
    def _mock_response(self, question: str, knowledge: List[Dict] = None) -> str:
        """模拟回复（用于未配置API时）"""
        if knowledge:
            response = f"关于「{question}」的相关信息：\n\n"
            for i, k in enumerate(knowledge[:5], 1):
                response += f"{i}. **{k.get('subject', '')}**\n"
                response += f"   - {k.get('predicate', '')}: {k.get('object', '')}\n\n"
            response += "\n如需更详细的信息，请继续提问。"
            return response
        else:
            return f"您好！您询问的是关于「{question}」的问题。\n\n这是一个关于轨道车辆制造工艺的问题。由于当前系统未配置大模型API，我将基于知识库为您提供相关信息。\n\n请尝试更具体的问题，例如：\n- 什么是转向架？\n- 车体的结构组成有哪些？\n- 焊接工艺有哪些要求？"
    
    def extract_entities(self, text: str) -> Dict:
        """实体抽取"""
        prompt = f"""请从以下文本中抽取轨道车辆制造工艺相关的实体：

【文本】：{text}

【实体类型】：
1. 工艺名称 - 如焊接、切割、装配等
2. 设备名称 - 如转向架、车体、轮对等
3. 材料名称 - 如铝合金、不锈钢等
4. 参数指标 - 如温度、压力、尺寸等

请以JSON格式输出，格式如下：
{{
    "工艺名称": ["实体1", "实体2"],
    "设备名称": ["实体1", "实体2"],
    "材料名称": ["实体1", "实体2"],
    "参数指标": ["实体1", "实体2"]
}}

只输出JSON，不要其他内容。"""

        if not self.api_key:
            # 模拟抽取结果
            return self._mock_extract_entities(text)
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # OpenAI兼容模式格式
            payload = {
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.3,
                "max_tokens": 1000
            }
            
            response = requests.post(self.api_url, headers=headers, json=payload, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                text_result = result.get("choices", [{}])[0].get("message", {}).get("content", "{}")
                # 尝试解析JSON
                try:
                    # 提取JSON部分
                    import re
                    json_match = re.search(r'\{[\s\S]*\}', text_result)
                    if json_match:
                        return json.loads(json_match.group())
                except:
                    pass
            return {"工艺名称": [], "设备名称": [], "材料名称": [], "参数指标": []}
            
        except Exception as e:
            return {"error": str(e)}
    
    def _mock_extract_entities(self, text: str) -> Dict:
        """模拟实体抽取"""
        entities = {
            "工艺名称": [],
            "设备名称": [],
            "材料名称": [],
            "参数指标": []
        }
        
        # 简单的关键词匹配
        process_keywords = ["焊接", "切割", "装配", "组装", "涂装", "检测", "热处理", "机加工"]
        equipment_keywords = ["转向架", "车体", "轮对", "车轮", "车轴", "制动", "底架", "侧墙", "端墙", "车顶"]
        material_keywords = ["铝合金", "不锈钢", "碳钢", "钢材", "铜", "橡胶"]
        
        for keyword in process_keywords:
            if keyword in text:
                entities["工艺名称"].append(keyword)
        
        for keyword in equipment_keywords:
            if keyword in text:
                entities["设备名称"].append(keyword)
                
        for keyword in material_keywords:
            if keyword in text:
                entities["材料名称"].append(keyword)
        
        return entities
    
    def extract_relations(self, text: str) -> Dict:
        """关系抽取"""
        prompt = f"""请从以下文本中抽取轨道车辆制造工艺相关的知识三元组：

【文本】：{text}

【关系类型】：
- 定义：描述某个概念是什么
- 组成：描述某个部件由哪些部分组成
- 适用材料：描述某个部件适用什么材料
- 工艺方法：描述某个部件使用什么工艺
- 功能：描述某个部件有什么功能
- 特点：描述某个事物的特点

请以JSON格式输出，格式如下：
{{
    "triples": [
        {{"subject": "主体", "predicate": "关系", "object": "客体"}},
        ...
    ]
}}

只输出JSON，不要其他内容。"""

        if not self.api_key:
            return self._mock_extract_relations(text)
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # OpenAI兼容模式格式
            payload = {
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.3,
                "max_tokens": 1500
            }
            
            response = requests.post(self.api_url, headers=headers, json=payload, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                text_result = result.get("choices", [{}])[0].get("message", {}).get("content", "{}")
                try:
                    import re
                    json_match = re.search(r'\{[\s\S]*\}', text_result)
                    if json_match:
                        return json.loads(json_match.group())
                except:
                    pass
            return {"triples": []}
            
        except Exception as e:
            return {"error": str(e)}
    
    def _mock_extract_relations(self, text: str) -> Dict:
        """模拟关系抽取"""
        triples = []
        
        # 简单的模式匹配
        if "转向架" in text:
            triples.append({
                "subject": "转向架",
                "predicate": "定义",
                "object": "介于车体与轨道之间的走行装置"
            })
        
        if "车体" in text:
            triples.append({
                "subject": "车体",
                "predicate": "组成",
                "object": "底架、端墙、侧墙、车顶"
            })
        
        if "焊接" in text:
            triples.append({
                "subject": "车体",
                "predicate": "工艺方法",
                "object": "焊接"
            })
        
        return {"triples": triples}
    
    def enhance_recommendations(self, query: str, recommendations: List[Dict]) -> List[Dict]:
        """使用Qwen增强推荐结果"""
        if not recommendations:
            return []
        
        # 简单返回推荐结果，可以后续增加AI增强逻辑
        for rec in recommendations:
            rec['relevance_score'] = rec.get('score', 0.8)
        
        return recommendations
