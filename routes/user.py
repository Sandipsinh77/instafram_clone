from flask import (Blueprint, render_template, redirect, url_for,
                   flash, request, current_app, jsonify)
from flask_login import login_required, current_user
from extensions import db
from models.user import User
from models.post import Post, Comment, Like
import os, uuid
from werkzeug.utils import secure_filename

user_bp = Blueprint('user', __name__)


def allowed_file(filename, allowed_set):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_set


def save_file(file, folder, allowed_set):
    if file and allowed_file(file.filename, allowed_set):
        ext      = file.filename.rsplit('.', 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{ext}"
        file.save(os.path.join(folder, filename))
        return filename
    return None


# ─────────────────────────────────────────────
#  FEED
# ─────────────────────────────────────────────
@user_bp.route('/')
@login_required
def feed():
    page  = request.args.get('page', 1, type=int)
    posts = current_user.feed_posts().paginate(
        page=page, per_page=current_app.config['POSTS_PER_PAGE'], error_out=False
    )
    return render_template('user/feed.html', posts=posts)


# ─────────────────────────────────────────────
#  EXPLORE
# ─────────────────────────────────────────────
@user_bp.route('/explore')
@login_required
def explore():
    page  = request.args.get('page', 1, type=int)
    query = request.args.get('q', '')
    if query:
        posts = Post.query.join(User).filter(
            User.is_banned == False,
            Post.caption.ilike(f'%{query}%')
        ).order_by(Post.created_at.desc()).paginate(
            page=page, per_page=current_app.config['POSTS_PER_PAGE'], error_out=False
        )
    else:
        posts = Post.query.join(User).filter(
            User.is_banned == False
        ).order_by(Post.created_at.desc()).paginate(
            page=page, per_page=current_app.config['POSTS_PER_PAGE'], error_out=False
        )
    return render_template('user/explore.html', posts=posts, query=query)


# ─────────────────────────────────────────────
#  PROFILE
# ─────────────────────────────────────────────
@user_bp.route('/profile/<username>')
@login_required
def profile(username):
    user  = User.query.filter_by(username=username).first_or_404()
    posts = Post.query.filter_by(user_id=user.id).order_by(Post.created_at.desc()).all()
    return render_template('user/profile.html', user=user, posts=posts)


@user_bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    if request.method == 'POST':
        current_user.full_name = request.form.get('full_name', '').strip() or current_user.full_name
        current_user.bio       = request.form.get('bio', '').strip()
        current_user.website   = request.form.get('website', '').strip()

        pic = request.files.get('profile_pic')
        if pic and pic.filename:
            filename = save_file(pic, current_app.config['UPLOAD_FOLDER_PHOTOS'],
                                 current_app.config['ALLOWED_PHOTO_EXT'])
            if filename:
                current_user.profile_pic = filename
            else:
                flash('Invalid image format.', 'danger')
                return redirect(url_for('user.edit_profile'))

        db.session.commit()
        flash('Profile updated!', 'success')
        return redirect(url_for('user.profile', username=current_user.username))

    return render_template('user/edit_profile.html')


# ─────────────────────────────────────────────
#  FOLLOW / UNFOLLOW
# ─────────────────────────────────────────────
@user_bp.route('/follow/<int:user_id>', methods=['POST'])
@login_required
def follow(user_id):
    user = User.query.get_or_404(user_id)
    if user == current_user:
        flash("You can't follow yourself.", 'warning')
    elif not current_user.is_following(user):
        current_user.follow(user)
        db.session.commit()
    return redirect(request.referrer or url_for('user.profile', username=user.username))


@user_bp.route('/unfollow/<int:user_id>', methods=['POST'])
@login_required
def unfollow(user_id):
    user = User.query.get_or_404(user_id)
    if current_user.is_following(user):
        current_user.unfollow(user)
        db.session.commit()
    return redirect(request.referrer or url_for('user.profile', username=user.username))


# ─────────────────────────────────────────────
#  POSTS
# ─────────────────────────────────────────────
@user_bp.route('/post/create', methods=['GET', 'POST'])
@login_required
def create_post():
    if request.method == 'POST':
        caption = request.form.get('caption', '').strip()
        media   = request.files.get('media')

        if not media or not media.filename:
            flash('Please select a photo or video.', 'danger')
            return render_template('user/create_post.html')

        ext = media.filename.rsplit('.', 1)[1].lower() if '.' in media.filename else ''

        if ext in current_app.config['ALLOWED_PHOTO_EXT']:
            filename   = save_file(media, current_app.config['UPLOAD_FOLDER_PHOTOS'],
                                   current_app.config['ALLOWED_PHOTO_EXT'])
            media_type = 'photo'
        elif ext in current_app.config['ALLOWED_VIDEO_EXT']:
            filename   = save_file(media, current_app.config['UPLOAD_FOLDER_VIDEOS'],
                                   current_app.config['ALLOWED_VIDEO_EXT'])
            media_type = 'video'
        else:
            flash('Unsupported file format.', 'danger')
            return render_template('user/create_post.html')

        if not filename:
            flash('File upload failed.', 'danger')
            return render_template('user/create_post.html')

        post = Post(user_id=current_user.id, caption=caption,
                    media_url=filename, media_type=media_type)
        db.session.add(post)
        db.session.commit()
        flash('Post shared!', 'success')
        return redirect(url_for('user.view_post', post_id=post.id))

    return render_template('user/create_post.html')


@user_bp.route('/post/<int:post_id>')
@login_required
def view_post(post_id):
    post     = Post.query.get_or_404(post_id)
    comments = Comment.query.filter_by(post_id=post_id).order_by(Comment.created_at.asc()).all()
    return render_template('user/view_post.html', post=post, comments=comments)


@user_bp.route('/post/<int:post_id>/delete', methods=['POST'])
@login_required
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    if post.user_id != current_user.id and not current_user.is_admin:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('user.feed'))
    db.session.delete(post)
    db.session.commit()
    flash('Post deleted.', 'info')
    return redirect(url_for('user.profile', username=current_user.username))


# ─────────────────────────────────────────────
#  LIKE (AJAX)
# ─────────────────────────────────────────────
@user_bp.route('/post/<int:post_id>/like', methods=['POST'])
@login_required
def toggle_like(post_id):
    post     = Post.query.get_or_404(post_id)
    existing = Like.query.filter_by(user_id=current_user.id, post_id=post_id).first()
    if existing:
        db.session.delete(existing)
        liked = False
    else:
        like = Like(user_id=current_user.id, post_id=post_id)
        db.session.add(like)
        liked = True
    db.session.commit()
    return jsonify({'liked': liked, 'count': post.like_count()})


# ─────────────────────────────────────────────
#  COMMENTS
# ─────────────────────────────────────────────
@user_bp.route('/post/<int:post_id>/comment', methods=['POST'])
@login_required
def add_comment(post_id):
    Post.query.get_or_404(post_id)
    body = request.form.get('body', '').strip()
    if not body:
        flash('Comment cannot be empty.', 'warning')
        return redirect(url_for('user.view_post', post_id=post_id))
    comment = Comment(user_id=current_user.id, post_id=post_id, body=body)
    db.session.add(comment)
    db.session.commit()
    return redirect(url_for('user.view_post', post_id=post_id))


@user_bp.route('/comment/<int:comment_id>/delete', methods=['POST'])
@login_required
def delete_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    if comment.user_id != current_user.id and not current_user.is_admin:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('user.feed'))
    post_id = comment.post_id
    db.session.delete(comment)
    db.session.commit()
    return redirect(url_for('user.view_post', post_id=post_id))
