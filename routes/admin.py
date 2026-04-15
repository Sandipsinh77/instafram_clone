from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from extensions import db
from models.user import User
from models.post import Post, Comment
from functools import wraps

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Admin access required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


# ─────────────────────────────────────────────
#  DASHBOARD
# ─────────────────────────────────────────────
@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    total_users   = User.query.filter_by(is_admin=False).count()
    active_users  = User.query.filter_by(is_admin=False, is_banned=False).count()
    banned_users  = User.query.filter_by(is_banned=True).count()
    total_posts   = Post.query.count()
    total_comments= Comment.query.count()
    recent_users  = User.query.filter_by(is_admin=False).order_by(User.created_at.desc()).limit(5).all()
    recent_posts  = Post.query.order_by(Post.created_at.desc()).limit(5).all()
    return render_template('admin/dashboard.html',
                           total_users=total_users, active_users=active_users,
                           banned_users=banned_users, total_posts=total_posts,
                           total_comments=total_comments,
                           recent_users=recent_users, recent_posts=recent_posts)


# ─────────────────────────────────────────────
#  USER MANAGEMENT
# ─────────────────────────────────────────────
@admin_bp.route('/users')
@login_required
@admin_required
def users():
    page  = request.args.get('page', 1, type=int)
    query = request.args.get('q', '')
    if query:
        user_list = User.query.filter(
            User.is_admin == False,
            (User.username.ilike(f'%{query}%') | User.email.ilike(f'%{query}%'))
        ).order_by(User.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
    else:
        user_list = User.query.filter_by(is_admin=False).order_by(
            User.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
    return render_template('admin/users.html', users=user_list, query=query)


@admin_bp.route('/users/<int:user_id>/ban', methods=['POST'])
@login_required
@admin_required
def ban_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.is_admin:
        flash('Cannot ban another admin.', 'danger')
        return redirect(url_for('admin.users'))
    user.is_banned = True
    user.is_active = False
    db.session.commit()
    flash(f'User @{user.username} has been banned.', 'warning')
    return redirect(url_for('admin.users'))


@admin_bp.route('/users/<int:user_id>/unban', methods=['POST'])
@login_required
@admin_required
def unban_user(user_id):
    user = User.query.get_or_404(user_id)
    user.is_banned = False
    user.is_active = True
    db.session.commit()
    flash(f'User @{user.username} has been unbanned.', 'success')
    return redirect(url_for('admin.users'))


@admin_bp.route('/users/<int:user_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.is_admin:
        flash('Cannot delete an admin account.', 'danger')
        return redirect(url_for('admin.users'))
    db.session.delete(user)
    db.session.commit()
    flash(f'User account permanently deleted.', 'info')
    return redirect(url_for('admin.users'))


@admin_bp.route('/users/<int:user_id>/view')
@login_required
@admin_required
def view_user(user_id):
    user  = User.query.get_or_404(user_id)
    posts = Post.query.filter_by(user_id=user_id).order_by(Post.created_at.desc()).all()
    return render_template('admin/view_user.html', user=user, posts=posts)


# ─────────────────────────────────────────────
#  POST MANAGEMENT
# ─────────────────────────────────────────────
@admin_bp.route('/posts')
@login_required
@admin_required
def posts():
    page      = request.args.get('page', 1, type=int)
    post_list = Post.query.order_by(Post.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False)
    return render_template('admin/posts.html', posts=post_list)


@admin_bp.route('/posts/<int:post_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    db.session.delete(post)
    db.session.commit()
    flash('Post removed.', 'info')
    return redirect(url_for('admin.posts'))
