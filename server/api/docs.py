from flask import Blueprint, request, jsonify
from pathlib import Path
from .db import get_binding_by_doc_id, update_binding, compute_hash

bp = Blueprint('docs', __name__, url_prefix='/api/docs')

DOCS_DIR = Path(__file__).parent.parent / 'docs' / 'docs'

def get_doc_path(doc_id):
    return DOCS_DIR / f'{doc_id}.md'

@bp.route('/update', methods=['POST'])
def update_doc():
    data = request.get_json()
    
    doc_id = data.get('doc_id')
    content = data.get('content')
    
    if not all([doc_id, content is not None]):
        return jsonify({'error': 'Missing required fields'}), 400
    
    doc_path = get_doc_path(doc_id)
    binding = get_binding_by_doc_id(doc_id)
    
    if not binding:
        return jsonify({'error': 'Binding not found'}), 404
    
    if compute_hash(content) == binding['doc_hash']:
        return jsonify({'status': 'no_change', 'message': 'Document unchanged'})
    
    current_doc_hash = None
    if doc_path.exists():
        current_doc_content = doc_path.read_text(encoding='utf-8')
        current_doc_hash = compute_hash(current_doc_content)
    
    if current_doc_hash and current_doc_hash != binding['doc_hash']:
        return jsonify({
            'status': 'conflict',
            'message': 'Document has been modified externally, please resolve conflict'
        }), 409
    
    doc_path.write_text(content, encoding='utf-8')
    update_binding(doc_id, doc_content=content)
    
    return jsonify({
        'status': 'success',
        'doc_id': doc_id,
        'needs_code_sync': True
    })

@bp.route('/list', methods=['GET'])
def list_docs():
    docs = []
    if DOCS_DIR.exists():
        for doc_file in DOCS_DIR.glob('*.md'):
            docs.append({
                'doc_id': doc_file.stem,
                'path': str(doc_file)
            })
    return jsonify({'docs': docs})
