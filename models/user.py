from extensions import db
from flask_login import UserMixin
from datetime import datetime


followers = db.Table(
    'followers',
    db.Column('follower_id', db.Integer, db.ForeignKey('user.id'), primary_key=True),
    db.Column('followed_id', db.Integer, db.ForeignKey('user.id'), primary_key=True)
)


class User(db.Model, UserMixin):
    __tablename__ = 'user'

    id          = db.Column(db.Integer, primary_key=True)
    username    = db.Column(db.String(50),  unique=True, nullable=False)
    email       = db.Column(db.String(120), unique=True, nullable=False)
    password    = db.Column(db.String(255), nullable=False)
    full_name   = db.Column(db.String(100), nullable=False)
    bio         = db.Column(db.Text,        default='')
    profile_pic = db.Column(db.String(255), default='default.jpg')
    website     = db.Column(db.String(200), default='')
    is_admin    = db.Column(db.Boolean,     default=False)
    is_active   = db.Column(db.Boolean,     default=True)
    is_banned   = db.Column(db.Boolean,     default=False)
    created_at  = db.Column(db.DateTime,    default=datetime.utcnow)

    # Relationships
    posts    = db.relationship('Post',    backref='author',  lazy='dynamic', cascade='all, delete-orphan')
    comments = db.relationship('Comment', backref='commenter', lazy='dynamic', cascade='all, delete-orphan')
    likes    = db.relationship('Like',    backref='liker',   lazy='dynamic', cascade='all, delete-orphan')

    followed = db.relationship(
        'User', secondary=followers,
        primaryjoin=(followers.c.follower_id == id),
        secondaryjoin=(followers.c.followed_id == id),
        backref=db.backref('followers_list', lazy='dynamic'),
        lazy='dynamic'
    )

    def get_id(self):
        return str(self.id)

    def is_active_account(self):
        return self.is_active and not self.is_banned

    def follow(self, user):
        if not self.is_following(user):
            self.followed.append(user)

    def unfollow(self, user):
        if self.is_following(user):
            self.followed.remove(user)

    def is_following(self, user):
        return self.followed.filter(followers.c.followed_id == user.id).count() > 0

    def followers_count(self):
        return self.followers_list.count()

    def following_count(self):
        return self.followed.count()

    def feed_posts(self):
        from models.post import Post
        followed_posts = Post.query.join(
            followers, (followers.c.followed_id == Post.user_id)
        ).filter(followers.c.follower_id == self.id)
        own_posts = Post.query.filter_by(user_id=self.id)
        return followed_posts.union(own_posts).order_by(Post.created_at.desc())

    def __repr__(self):
        return f'<User {self.username}>'
