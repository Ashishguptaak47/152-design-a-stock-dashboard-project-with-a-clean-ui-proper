import os
from flask import Flask

def create_app(test_config=None):
    app = Flask(__name__, template_folder='templates', static_folder='static')
    app.config.from_mapping(
        SECRET_KEY=os.environ.get('SECRET_KEY', 'apex-stock-secret-key-42'),
        TESTING=False
    )

    if test_config:
        app.config.update(test_config)

    from app.routes.views import views_bp
    from app.routes.api import api_bp

    app.register_blueprint(views_bp)
    app.register_blueprint(api_bp, url_prefix='/api')

    return app
