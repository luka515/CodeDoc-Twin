from flask import Blueprint, request, jsonify
from pathlib import Path
from .db import (
    get_binding_by_doc_id,
    create_binding,
    update_binding,
    compute_hash
)

bp = Blueprint('sync', __name__, url_prefix='/api/sync')

DOCS_DIR = Path(__file__).parent.parent / 'docs' / 'docs'

def get_doc_path(doc_id):
    return DOCS_DIR / f'{doc_id}.md'

@bp.route('/code-to-doc', methods=['POST'])
def code_to_doc():
    data = request.get_json()
    
    doc_id = data.get('doc_id')
    file_path = data.get('file_path')
    start_line = data.get('start_line')
    end_line = data.get('end_line')
    comment_content = data.get('comment_content')
    
    if not all([doc_id, file_path, start_line is not None, end_line is not None, comment_content is not None]):
        return jsonify({'error': 'Missing required fields'}), 400
    
    binding = get_binding_by_doc_id(doc_id)
    doc_path = get_doc_path(doc_id)
    
    if binding:
        if compute_hash(comment_content) == binding['comment_hash']:
            return jsonify({'status': 'no_change', 'message': 'Comment unchanged'})
        
        doc_hash = binding['doc_hash']
        if doc_path.exists():
            current_doc_content = doc_path.read_text(encoding='utf-8')
            if compute_hash(current_doc_content) != doc_hash:
                return jsonify({
                    'status': 'conflict',
                    'message': 'Document has been modified, please resolve conflict'
                }), 409
        
        doc_path.write_text(comment_content, encoding='utf-8')
        update_binding(doc_id, start_line=start_line, end_line=end_line, comment_content=comment_content, doc_content=comment_content)
    else:
        doc_path.parent.mkdir(exist_ok=True)
        doc_path.write_text(comment_content, encoding='utf-8')
        create_binding(doc_id, file_path, start_line, end_line, comment_content, comment_content)
    
    return jsonify({'status': 'success', 'doc_id': doc_id})

@bp.route('/doc-content', methods=['GET'])
def get_doc_content():
    doc_id = request.args.get('doc_id')
    if not doc_id:
        return jsonify({'error': 'doc_id is required'}), 400
    
    doc_path = get_doc_path(doc_id)
    if not doc_path.exists():
        return jsonify({'error': 'Document not found'}), 404
    
    content = doc_path.read_text(encoding='utf-8')
    return jsonify({'doc_id': doc_id, 'content': content})

@bp.route('/bindings', methods=['GET'])
def get_bindings():
    from .db import get_all_bindings
    return jsonify({'bindings': get_all_bindings()})
