import requests
import time
import threading
from pathlib import Path
from .parser import parse_file, extract_clean_content, update_comment_in_file

API_BASE = 'http://127.0.0.1:8765'

class SyncManager:
    def __init__(self, watch_dir=None):
        self.watch_dir = watch_dir or Path.cwd()
        self.bindings_cache = {}
        self.running = False
        self.poll_thread = None
    
    def sync_code_to_doc(self, file_path):
        print(f'[Sync] 检查文件: {file_path}')
        
        doc_comments = parse_file(file_path)
        if not doc_comments:
            return
        
        for comment in doc_comments:
            doc_id = comment['doc_id']
            clean_content = extract_clean_content(comment['content'])
            
            print(f'  → 同步 doc_id: {doc_id}')
            
            try:
                response = requests.post(f'{API_BASE}/api/sync/code-to-doc', json={
                    'doc_id': doc_id,
                    'file_path': str(Path(file_path).absolute()),
                    'start_line': comment['start_line'],
                    'end_line': comment['end_line'],
                    'comment_content': clean_content
                })
                
                if response.status_code == 200:
                    result = response.json()
                    if result.get('status') == 'success':
                        print(f'    ✓ 同步成功')
                    elif result.get('status') == 'no_change':
                        print(f'    - 无变化')
                elif response.status_code == 409:
                    print(f'    ✗ 冲突: {response.json().get("message")}')
                else:
                    print(f'    ✗ 错误: {response.text}')
            
            except Exception as e:
                print(f'    ✗ 请求失败: {e}')
    
    def poll_doc_changes(self):
        while self.running:
            try:
                response = requests.get(f'{API_BASE}/api/sync/bindings')
                if response.status_code == 200:
                    bindings = response.json().get('bindings', [])
                    
                    for binding in bindings:
                        doc_id = binding['doc_id']
                        file_path = binding['file_path']
                        
                        try:
                            doc_resp = requests.get(f'{API_BASE}/api/sync/doc-content', params={'doc_id': doc_id})
                            if doc_resp.status_code == 200:
                                doc_content = doc_resp.json().get('content', '')
                                
                                last_doc_sync = binding.get('last_doc_sync')
                                last_code_sync = binding.get('last_code_sync')
                                
                                if last_doc_sync and last_code_sync and last_doc_sync > last_code_sync:
                                    print(f'[Sync] 文档 {doc_id} 有更新，回写到代码')
                                    update_comment_in_file(
                                        file_path,
                                        doc_id,
                                        doc_content,
                                        binding['start_line'],
                                        binding['end_line']
                                    )
                        
                        except Exception as e:
                            print(f'[Sync] 检查文档 {doc_id} 失败: {e}')
            
            except Exception as e:
                print(f'[Sync] 轮询失败: {e}')
            
            time.sleep(10)
    
    def start(self):
        self.running = True
        self.poll_thread = threading.Thread(target=self.poll_doc_changes, daemon=True)
        self.poll_thread.start()
        print('[Sync] 文档变更轮询已启动')
    
    def stop(self):
        self.running = False
        if self.poll_thread:
            self.poll_thread.join()
