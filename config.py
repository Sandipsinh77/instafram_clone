import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'instagram-clone-super-secret-key-2024'

    # MySQL / XAMPP Configuration
    MYSQL_HOST     = 'localhost'
    MYSQL_PORT     = 3306
    MYSQL_USER     = 'root'
    MYSQL_PASSWORD = ''          # XAMPP default: empty password
    MYSQL_DB       = 'instagram_clone'

    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}"
        f"@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # File uploads
    UPLOAD_FOLDER_PHOTOS = os.path.join(BASE_DIR, 'static', 'uploads', 'photos')
    UPLOAD_FOLDER_VIDEOS = os.path.join(BASE_DIR, 'static', 'uploads', 'videos')
    MAX_CONTENT_LENGTH  = 100 * 1024 * 1024   # 100 MB max upload
    ALLOWED_PHOTO_EXT   = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    ALLOWED_VIDEO_EXT   = {'mp4', 'mov', 'avi', 'mkv', 'webm'}

    # Pagination
    POSTS_PER_PAGE = 12
