from extensions import db
from datetime import datetime


class Post(db.Model):
    __tablename__ = 'post'

    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    caption     = db.Column(db.Text, default='')
    media_url   = db.Column(db.String(255), nullable=False)
    media_type  = db.Column(db.String(10),  nullable=False)   # 'photo' | 'video'
    created_at  = db.Column(db.DateTime,    default=datetime.utcnow)

    comments = db.relationship('Comment', backref='post', lazy='dynamic', cascade='all, delete-orphan')
    likes    = db.relationship('Like',    backref='post', lazy='dynamic', cascade='all, delete-orphan')

    def like_count(self):
        return self.likes.count()

    def comment_count(self):
        return self.comments.count()

    def is_liked_by(self, user):
        from models.like import Like
        return Like.query.filter_by(user_id=user.id, post_id=self.id).count() > 0

    def __repr__(self):
        return f'<Post {self.id}>'


class Comment(db.Model):
    __tablename__ = 'comment'

    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('user.id'),    nullable=False)
    post_id    = db.Column(db.Integer, db.ForeignKey('post.id'),    nullable=False)
    body       = db.Column(db.Text,    nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Comment {self.id}>'


class Like(db.Model):
    __tablename__ = 'like'

    id      = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)

    __table_args__ = (db.UniqueConstraint('user_id', 'post_id', name='unique_like'),)

    def __repr__(self):
        return f'<Like {self.id}>'
