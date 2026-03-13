from flask import Flask, jsonify
from flask_cors import CORS
from .db import init_db
from . import sync, docs

def create_app():
    app = Flask(__name__)
    CORS(app)
    
    init_db()
    
    app.register_blueprint(sync.bp)
    app.register_blueprint(docs.bp)
    
    @app.route('/health')
    def health():
        return jsonify({'status': 'ok', 'service': 'CodeDoc Twin API'})
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='127.0.0.1', port=8765, debug=False)
