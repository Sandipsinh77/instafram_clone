from flask import Flask
from flask_login import LoginManager
from config import Config
from extensions import db, bcrypt
from routes.auth import auth_bp
from routes.user import user_bp
from routes.admin import admin_bp
import os

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    bcrypt.init_app(app)

    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info'

    from models.user import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(user_bp, url_prefix='')
    app.register_blueprint(admin_bp, url_prefix='/admin')

    # Ensure upload folders exist
    os.makedirs(app.config['UPLOAD_FOLDER_PHOTOS'], exist_ok=True)
    os.makedirs(app.config['UPLOAD_FOLDER_VIDEOS'], exist_ok=True)

    with app.app_context():
        db.create_all()
        create_default_admin(app)

    return app


def create_default_admin(app):
    from models.user import User
    from extensions import bcrypt
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        hashed_pw = bcrypt.generate_password_hash('admin123').decode('utf-8')
        admin_user = User(
            username='admin',
            email='admin@instagram.com',
            password=hashed_pw,
            full_name='Administrator',
            is_admin=True,
            is_active=True
        )
        db.session.add(admin_user)
        db.session.commit()
        print("✅ Default admin created: admin / admin123")


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
