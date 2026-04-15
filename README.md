# 📸 Pixagram — Professional Instagram Clone

A full-featured, production-quality Instagram clone built with **Python (Flask)** and **MySQL (XAMPP)**. Features a dark, refined aesthetic with all core social-media functionality.

---

## ✨ Features

### 👤 User Features
| Feature | Details |
|---|---|
| Register / Login | Secure bcrypt-hashed passwords, session management |
| Profile | Avatar upload, bio, website, stats (posts/followers/following) |
| Edit Profile | Update name, bio, website, profile picture |
| Follow / Unfollow | Follow any user, see their posts in your feed |
| Upload Posts | Photos (JPG, PNG, GIF, WEBP) and Videos (MP4, MOV, AVI, WEBM) |
| Feed | Personalized feed of posts from people you follow |
| Explore | Browse all posts, search by caption |
| Like Posts | Instant AJAX likes with animated heart |
| Comment | Add/delete comments on any post |
| Delete Posts | Delete your own posts |

### 🛡️ Admin Features
| Feature | Details |
|---|---|
| Dashboard | Live stats: users, posts, comments, banned count |
| User Management | View all users, search by name/email |
| Ban / Unban Users | Instantly block a user's login access |
| Delete Users | Permanently remove user + all their data |
| Post Management | View all posts, delete any post |
| User Detail View | Inspect a user's profile, stats, and posts |

---

## 🗂️ Project Structure

```
instagram_clone/
│
├── app.py                  # App factory + entry point
├── config.py               # MySQL & app configuration
├── extensions.py           # SQLAlchemy, Bcrypt instances
├── requirements.txt        # Python dependencies
├── schema.sql              # Manual DB schema (reference)
│
├── models/
│   ├── __init__.py
│   ├── user.py             # User model + followers many-to-many
│   ├── post.py             # Post, Comment, Like models
│   └── like.py             # Like re-export
│
├── routes/
│   ├── __init__.py
│   ├── auth.py             # Register, Login, Logout
│   ├── user.py             # Feed, Profile, Posts, Likes, Comments
│   └── admin.py            # Admin dashboard & management
│
├── templates/
│   ├── base.html           # Base layout with navbar
│   ├── auth/
│   │   ├── login.html
│   │   └── register.html
│   ├── user/
│   │   ├── feed.html
│   │   ├── profile.html
│   │   ├── edit_profile.html
│   │   ├── create_post.html
│   │   ├── view_post.html
│   │   ├── explore.html
│   │   └── _post_card.html  # Reusable post card partial
│   └── admin/
│       ├── dashboard.html
│       ├── users.html
│       ├── posts.html
│       └── view_user.html
│
└── static/
    ├── css/style.css        # Full dark theme stylesheet
    ├── js/main.js           # AJAX likes, preview, drag-drop
    └── uploads/
        ├── photos/          # Uploaded images
        └── videos/          # Uploaded videos
```

---

## ⚙️ Requirements

### Software
- Python **3.9+**
- **XAMPP** (Apache + MySQL)
- pip

### Python Packages
```
Flask==3.0.3
Flask-SQLAlchemy==3.1.1
Flask-Login==0.6.3
Flask-Bcrypt==1.0.1
PyMySQL==1.1.1
cryptography==42.0.8
Werkzeug==3.0.4
```

---

## 🚀 Setup & Installation

### Step 1 — Start XAMPP
1. Open **XAMPP Control Panel**
2. Start **Apache** and **MySQL**
3. Click **Admin** next to MySQL (opens phpMyAdmin)

### Step 2 — Create the Database
**Option A — phpMyAdmin (GUI)**
1. Click **"New"** in the left sidebar
2. Database name: `instagram_clone`
3. Collation: `utf8mb4_unicode_ci`
4. Click **Create**

**Option B — SQL tab in phpMyAdmin**
```sql
CREATE DATABASE instagram_clone CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

> ⚡ Flask-SQLAlchemy will auto-create all tables on first run — no need to run `schema.sql` manually. It is provided as a reference only.

### Step 3 — Configure Database (if needed)
Open `config.py` and verify your XAMPP credentials:

```python
MYSQL_HOST     = 'localhost'
MYSQL_PORT     = 3306
MYSQL_USER     = 'root'
MYSQL_PASSWORD = ''       # XAMPP default is empty
MYSQL_DB       = 'instagram_clone'
```

> If you set a MySQL root password in XAMPP, update `MYSQL_PASSWORD` accordingly.

### Step 4 — Create Virtual Environment
```bash
cd instagram_clone
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### Step 5 — Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 6 — Run the App
```bash
python app.py
```

Open your browser at: **http://localhost:5000**

---

## 🔑 Default Admin Account

On first run, an admin account is automatically created:

| Field    | Value           |
|----------|-----------------|
| Username | `admin`         |
| Password | `admin123`      |
| Email    | `admin@instagram.com` |

> ⚠️ **Change the admin password immediately after first login** — go to Edit Profile.

---

## 🗄️ Database Schema

### `user`
| Column | Type | Description |
|---|---|---|
| id | INT PK | Auto-increment ID |
| username | VARCHAR(50) UNIQUE | Login handle |
| email | VARCHAR(120) UNIQUE | Email address |
| password | VARCHAR(255) | Bcrypt hash |
| full_name | VARCHAR(100) | Display name |
| bio | TEXT | Profile bio |
| profile_pic | VARCHAR(255) | Filename of uploaded photo |
| website | VARCHAR(200) | External URL |
| is_admin | TINYINT | 1 = admin |
| is_active | TINYINT | 0 = inactive |
| is_banned | TINYINT | 1 = banned |
| created_at | DATETIME | Registration timestamp |

### `followers` (junction)
| Column | Type | Description |
|---|---|---|
| follower_id | INT FK → user | Who follows |
| followed_id | INT FK → user | Who is followed |

### `post`
| Column | Type | Description |
|---|---|---|
| id | INT PK | Auto-increment ID |
| user_id | INT FK → user | Author |
| caption | TEXT | Post caption |
| media_url | VARCHAR(255) | Saved filename |
| media_type | VARCHAR(10) | `photo` or `video` |
| created_at | DATETIME | Upload timestamp |

### `comment`
| Column | Type | Description |
|---|---|---|
| id | INT PK | Auto-increment ID |
| user_id | INT FK → user | Commenter |
| post_id | INT FK → post | Post commented on |
| body | TEXT | Comment text |
| created_at | DATETIME | Timestamp |

### `like`
| Column | Type | Description |
|---|---|---|
| id | INT PK | Auto-increment ID |
| user_id | INT FK → user | Who liked |
| post_id | INT FK → post | Post liked |
| UNIQUE | (user_id, post_id) | One like per user per post |

---

## 🔐 Security Features

- Passwords hashed with **bcrypt** (never stored plain)
- Flask **SECRET_KEY** for session signing
- Admin routes protected with custom `@admin_required` decorator
- File uploads restricted to allowed extensions only
- Unique filenames (UUID) prevent file conflicts and path traversal
- Banned users can't log in

---

## 📁 File Upload Limits

| Type | Allowed Extensions | Max Size |
|---|---|---|
| Photos | JPG, JPEG, PNG, GIF, WEBP | 100 MB |
| Videos | MP4, MOV, AVI, MKV, WEBM | 100 MB |

To change the limit, edit `config.py`:
```python
MAX_CONTENT_LENGTH = 100 * 1024 * 1024  # bytes
```

---

## 🛠️ Common Issues

| Problem | Solution |
|---|---|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` with venv active |
| MySQL connection refused | Make sure XAMPP MySQL is running |
| `Access denied for user 'root'` | Set correct password in `config.py` |
| Uploads not showing | Check that `static/uploads/photos/` and `static/uploads/videos/` exist |
| Tables not created | Delete and recreate the DB, then restart the app |

---

## 🧪 Test Accounts (create manually after setup)

After starting the app, register test users at `http://localhost:5000/auth/register`.

---

## 📌 Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3 + Flask 3 |
| ORM | Flask-SQLAlchemy |
| Auth | Flask-Login + Flask-Bcrypt |
| Database | MySQL 8 (via XAMPP) |
| Driver | PyMySQL |
| Frontend | Jinja2 + Vanilla JS |
| Fonts | Playfair Display + DM Sans |
| Icons | Font Awesome 6 |

---

*Built with ❤️ — Pixagram Instagram Clone*
