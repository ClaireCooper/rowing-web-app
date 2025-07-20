from flask import Flask
from flask_bootstrap import Bootstrap5

bootstrap = Bootstrap5()


def create_app():
    app = Flask(__name__)
    app.config.from_prefixed_env()

    bootstrap.init_app(app)

    from .main import main_bp as main_blueprint

    app.register_blueprint(main_blueprint)

    from .error import error as error_blueprint

    app.register_blueprint(error_blueprint)

    return app
