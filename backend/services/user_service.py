# -*- coding: utf-8 -*-
"""
用户服务 - 基于JSON文件的轻量级实现
"""

import os
import json
import hashlib
from typing import Dict, Optional
from datetime import datetime

class UserService:
    """用户服务类"""
    
    def __init__(self):
        self.data_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'users.json')
        self.users = {}
        self._load_data()
    
    def _load_data(self):
        """加载用户数据"""
        try:
            if os.path.exists(self.data_path):
                with open(self.data_path, 'r', encoding='utf-8') as f:
                    self.users = json.load(f)
            else:
                # 创建默认管理员账户
                self.users = {
                    'admin': {
                        'username': 'admin',
                        'password': self._hash_password('admin123'),
                        'email': 'admin@example.com',
                        'roles': ['admin'],
                        'avatar': '',
                        'introduction': '系统管理员',
                        'created_at': datetime.now().isoformat()
                    },
                    'user': {
                        'username': 'user',
                        'password': self._hash_password('user123'),
                        'email': 'user@example.com',
                        'roles': ['user'],
                        'avatar': '',
                        'introduction': '普通用户',
                        'created_at': datetime.now().isoformat()
                    }
                }
                self._save_data()
                
        except Exception as e:
            print(f"加载用户数据失败: {e}")
            self.users = {}
    
    def _save_data(self):
        """保存用户数据"""
        try:
            os.makedirs(os.path.dirname(self.data_path), exist_ok=True)
            with open(self.data_path, 'w', encoding='utf-8') as f:
                json.dump(self.users, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存用户数据失败: {e}")
    
    def _hash_password(self, password: str) -> str:
        """密码哈希"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_user(self, username: str, password: str) -> bool:
        """验证用户"""
        user = self.users.get(username)
        if user:
            return user['password'] == self._hash_password(password)
        return False
    
    def user_exists(self, username: str) -> bool:
        """检查用户是否存在"""
        return username in self.users
    
    def create_user(self, username: str, password: str, email: str = '') -> bool:
        """创建用户"""
        if self.user_exists(username):
            return False
        
        try:
            self.users[username] = {
                'username': username,
                'password': self._hash_password(password),
                'email': email,
                'roles': ['user'],
                'avatar': '',
                'introduction': '',
                'created_at': datetime.now().isoformat()
            }
            self._save_data()
            return True
        except Exception as e:
            print(f"创建用户失败: {e}")
            return False
    
    def get_user(self, username: str) -> Optional[Dict]:
        """获取用户信息"""
        user = self.users.get(username)
        if user:
            # 返回用户信息（不包含密码）
            return {
                'username': user['username'],
                'email': user.get('email', ''),
                'roles': user.get('roles', ['user']),
                'avatar': user.get('avatar', ''),
                'introduction': user.get('introduction', ''),
                'created_at': user.get('created_at', '')
            }
        return None
    
    def update_user(self, username: str, data: Dict) -> bool:
        """更新用户信息"""
        if not self.user_exists(username):
            return False
        
        try:
            user = self.users[username]
            
            # 更新允许的字段
            if 'email' in data:
                user['email'] = data['email']
            if 'introduction' in data:
                user['introduction'] = data['introduction']
            if 'avatar' in data:
                user['avatar'] = data['avatar']
            if 'password' in data and data['password']:
                user['password'] = self._hash_password(data['password'])
            
            user['updated_at'] = datetime.now().isoformat()
            self._save_data()
            return True
        except Exception as e:
            print(f"更新用户失败: {e}")
            return False
    
    def delete_user(self, username: str) -> bool:
        """删除用户"""
        if username == 'admin':
            return False  # 不允许删除管理员
        
        if username in self.users:
            del self.users[username]
            self._save_data()
            return True
        return False
    
    def get_all_users(self) -> list:
        """获取所有用户列表"""
        return [
            {
                'username': user['username'],
                'email': user.get('email', ''),
                'roles': user.get('roles', ['user']),
                'created_at': user.get('created_at', '')
            }
            for user in self.users.values()
        ]
