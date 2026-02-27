#!/usr/bin/env python3
"""
Token Analyzer Web Server
提供Web界面分析OpenClaw session的token消耗
"""

import json
import os
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

OPENCLAW_DIR = Path.home() / '.openclaw'

class SessionAnalyzer:
    def __init__(self, session_file: Path):
        self.session_file = session_file
        self.messages = []
        self._load_session()
    
    def _load_session(self):
        """加载session JSONL文件"""
        try:
            with open(self.session_file, 'r') as f:
                for line in f:
                    if line.strip():
                        self.messages.append(json.loads(line))
        except Exception as e:
            print(f"Error loading {self.session_file}: {e}")
    
    def get_all_message_ids(self) -> List[Dict]:
        """提取所有user message的外部message_id"""
        message_ids = []
        
        for msg in self.messages:
            if msg.get('type') != 'message':
                continue
            
            message_data = msg.get('message', {})
            if message_data.get('role') != 'user':
                continue
            
            # 从content中提取message_id
            content = message_data.get('content', [])
            for item in content:
                if isinstance(item, dict) and 'text' in item:
                    text = item['text']
                    # 查找 "message_id": "xxx" 模式
                    if '"message_id"' in text:
                        try:
                            # 简单解析
                            lines = text.split('\n')
                            for line in lines:
                                if '"message_id"' in line:
                                    # 提取message_id值
                                    msg_id = line.split('"message_id"')[1].split('"')[1]
                                    timestamp = message_data.get('timestamp', 0)
                                    
                                    # 提取用户消息预览
                                    preview = ""
                                    for l in lines:
                                        if l.strip() and not l.strip().startswith('{') and not l.strip().startswith('"'):
                                            preview = l.strip()[:100]
                                            break
                                    
                                    message_ids.append({
                                        'message_id': msg_id,
                                        'timestamp': timestamp,
                                        'preview': preview,
                                        'internal_id': msg.get('id')
                                    })
                                    break
                        except:
                            continue
        
        return message_ids
    
    def get_user_message_content(self, message_id: str) -> Optional[str]:
        """获取user message的原文"""
        for msg in self.messages:
            if msg.get('type') != 'message':
                continue
            
            message_data = msg.get('message', {})
            if message_data.get('role') != 'user':
                continue
            
            content = message_data.get('content', [])
            for item in content:
                if isinstance(item, dict) and 'text' in item:
                    if message_id in item['text']:
                        return item['text']
        
        return None
    
    def analyze_from_message(self, message_id: str) -> Dict:
        """从指定message_id开始分析后续所有操作的token消耗"""
        # 先找到这个message_id对应的internal_id
        start_idx = None
        for idx, msg in enumerate(self.messages):
            if msg.get('type') != 'message':
                continue
            
            message_data = msg.get('message', {})
            content = message_data.get('content', [])
            
            for item in content:
                if isinstance(item, dict) and 'text' in item:
                    if message_id in item['text']:
                        start_idx = idx
                        break
            
            if start_idx is not None:
                break
        
        if start_idx is None:
            return {
                'error': f'Message ID {message_id} not found',
                'session_file': str(self.session_file)
            }
        
        # 找到下一条user message的索引（如果有）
        next_user_idx = None
        for idx in range(start_idx + 1, len(self.messages)):
            msg = self.messages[idx]
            if msg.get('type') == 'message':
                message_data = msg.get('message', {})
                if message_data.get('role') == 'user':
                    # 检查是否是真实用户消息（包含message_id）
                    content = message_data.get('content', [])
                    for item in content:
                        if isinstance(item, dict) and 'text' in item:
                            if '"message_id"' in item['text'] or 'Conversation info' in item['text']:
                                next_user_idx = idx
                                break
                if next_user_idx is not None:
                    break
        
        # 确定分析范围：从start_idx到next_user_idx（如果有），否则到最后
        end_idx = next_user_idx if next_user_idx is not None else len(self.messages)
        
        # 统计数据
        total_input = 0
        total_output = 0
        total_cache_read = 0
        total_cache_write = 0
        total_cost = 0.0
        
        operations = []
        
        # 只分析当前message对应的assistant消息（到下一条user message之前）
        for msg in self.messages[start_idx:end_idx]:
            if msg.get('type') != 'message':
                continue
            
            message_data = msg.get('message', {})
            role = message_data.get('role')
            
            if role == 'assistant':
                usage = message_data.get('usage', {})
                cost_data = usage.get('cost', {})
                
                input_tokens = usage.get('input', 0)
                output_tokens = usage.get('output', 0)
                cache_read = usage.get('cacheRead', 0)
                cache_write = usage.get('cacheWrite', 0)
                op_cost = cost_data.get('total', 0.0)
                
                total_input += input_tokens
                total_output += output_tokens
                total_cache_read += cache_read
                total_cache_write += cache_write
                total_cost += op_cost
                
                # 提取操作摘要
                content = message_data.get('content', [])
                tools_used = []
                has_thinking = False
                text_preview = ""
                
                for item in content:
                    if isinstance(item, dict):
                        if item.get('type') == 'toolCall':
                            tools_used.append(item.get('name', 'unknown'))
                        elif item.get('type') == 'thinking':
                            has_thinking = True
                        elif item.get('type') == 'text' and not text_preview:
                            text = item.get('text', '')
                            text_preview = text[:100] + '...' if len(text) > 100 else text
                
                operations.append({
                    'timestamp': message_data.get('timestamp'),
                    'model': message_data.get('model', 'unknown'),
                    'input_tokens': input_tokens,
                    'output_tokens': output_tokens,
                    'cache_read': cache_read,
                    'cache_write': cache_write,
                    'cost': op_cost,
                    'tools_used': tools_used,
                    'has_thinking': has_thinking,
                    'text_preview': text_preview
                })
        
        # 获取user message原文
        user_message_content = self.get_user_message_content(message_id)
        
        return {
            'message_id': message_id,
            'session_file': str(self.session_file),
            'user_message': user_message_content,
            'total_operations': len(operations),
            'total_tokens': {
                'input': total_input,
                'output': total_output,
                'cache_read': total_cache_read,
                'cache_write': total_cache_write,
                'total': total_input + total_output + total_cache_read + total_cache_write
            },
            'total_cost_usd': round(total_cost, 6),
            'operations': operations
        }

@app.route('/api/agents')
def get_agents():
    """获取所有agent列表"""
    agents_dir = OPENCLAW_DIR / 'agents'
    
    if not agents_dir.exists():
        return jsonify({'error': 'Agents directory not found'}), 404
    
    agents = []
    for agent_dir in agents_dir.iterdir():
        if agent_dir.is_dir():
            sessions_dir = agent_dir / 'sessions'
            session_count = 0
            if sessions_dir.exists():
                session_count = len(list(sessions_dir.glob('*.jsonl')))
            
            agents.append({
                'id': agent_dir.name,
                'path': str(agent_dir),
                'session_count': session_count
            })
    
    return jsonify({'agents': agents})

@app.route('/api/agents/<agent_id>/sessions')
def get_sessions(agent_id):
    """获取指定agent的所有sessions（只返回有真实用户消息的）"""
    sessions_dir = OPENCLAW_DIR / 'agents' / agent_id / 'sessions'
    
    if not sessions_dir.exists():
        return jsonify({'error': f'Sessions directory not found for agent {agent_id}'}), 404
    
    sessions = []
    for session_file in sessions_dir.glob('*.jsonl'):
        # 跳过特殊文件
        if '.deleted' in session_file.name or '.reset' in session_file.name or '.lock' in session_file.name:
            continue
        
        # 检查是否有真实用户消息
        analyzer = SessionAnalyzer(session_file)
        message_ids = analyzer.get_all_message_ids()
        
        if len(message_ids) == 0:
            continue  # 跳过没有真实用户消息的session
        
        stat = session_file.stat()
        sessions.append({
            'id': session_file.stem,
            'filename': session_file.name,
            'size': stat.st_size,
            'modified': stat.st_mtime,
            'modified_str': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
            'message_count': len(message_ids)
        })
    
    # 按修改时间倒序
    sessions.sort(key=lambda x: x['modified'], reverse=True)
    
    return jsonify({'sessions': sessions})

@app.route('/api/agents/<agent_id>/sessions/<session_id>/messages')
def get_messages(agent_id, session_id):
    """获取指定session的所有message IDs（包含total cost）"""
    session_file = OPENCLAW_DIR / 'agents' / agent_id / 'sessions' / f'{session_id}.jsonl'
    
    if not session_file.exists():
        return jsonify({'error': 'Session file not found'}), 404
    
    analyzer = SessionAnalyzer(session_file)
    message_ids = analyzer.get_all_message_ids()
    
    # 为每个message计算token统计和cost，并获取user message内容
    for msg in message_ids:
        result = analyzer.analyze_from_message(msg['message_id'])
        msg['total_cost'] = result.get('total_cost_usd', 0)
        msg['operations_count'] = result.get('total_operations', 0)
        msg['total_tokens'] = result.get('total_tokens', {})
        msg['user_message'] = result.get('user_message', '')
    
    return jsonify({
        'session_id': session_id,
        'message_ids': message_ids
    })

@app.route('/api/agents/<agent_id>/sessions/<session_id>/analyze/<message_id>')
def analyze_message(agent_id, session_id, message_id):
    """分析指定message的token消耗"""
    session_file = OPENCLAW_DIR / 'agents' / agent_id / 'sessions' / f'{session_id}.jsonl'
    
    if not session_file.exists():
        return jsonify({'error': 'Session file not found'}), 404
    
    analyzer = SessionAnalyzer(session_file)
    result = analyzer.analyze_from_message(message_id)
    
    return jsonify(result)

@app.route('/')
def index():
    """提供前端HTML"""
    return send_from_directory('.', 'token-analyzer.html')

if __name__ == '__main__':
    print("🦞 OpenClaw Token Analyzer Server")
    print("=" * 60)
    print(f"📂 OpenClaw Directory: {OPENCLAW_DIR}")
    print(f"🌐 Server starting on http://localhost:5099")
    print("=" * 60)
    app.run(host='127.0.0.1', port=5099, debug=True)
