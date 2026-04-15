-- ============================================================
--  PIXAGRAM — MySQL Database Schema (XAMPP)
--  Run this in phpMyAdmin SQL tab OR MySQL CLI
-- ============================================================

CREATE DATABASE IF NOT EXISTS instagram_clone
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE instagram_clone;

-- Flask-SQLAlchemy will auto-create all tables on first run.
-- This file is provided as a reference / manual setup option.

-- Users table
CREATE TABLE IF NOT EXISTS `user` (
  `id`          INT          NOT NULL AUTO_INCREMENT,
  `username`    VARCHAR(50)  NOT NULL UNIQUE,
  `email`       VARCHAR(120) NOT NULL UNIQUE,
  `password`    VARCHAR(255) NOT NULL,
  `full_name`   VARCHAR(100) NOT NULL,
  `bio`         TEXT         DEFAULT '',
  `profile_pic` VARCHAR(255) DEFAULT 'default.jpg',
  `website`     VARCHAR(200) DEFAULT '',
  `is_admin`    TINYINT(1)   DEFAULT 0,
  `is_active`   TINYINT(1)   DEFAULT 1,
  `is_banned`   TINYINT(1)   DEFAULT 0,
  `created_at`  DATETIME     DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Followers (many-to-many self-ref)
CREATE TABLE IF NOT EXISTS `followers` (
  `follower_id` INT NOT NULL,
  `followed_id` INT NOT NULL,
  PRIMARY KEY (`follower_id`, `followed_id`),
  FOREIGN KEY (`follower_id`) REFERENCES `user`(`id`) ON DELETE CASCADE,
  FOREIGN KEY (`followed_id`) REFERENCES `user`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Posts
CREATE TABLE IF NOT EXISTS `post` (
  `id`         INT          NOT NULL AUTO_INCREMENT,
  `user_id`    INT          NOT NULL,
  `caption`    TEXT         DEFAULT '',
  `media_url`  VARCHAR(255) NOT NULL,
  `media_type` VARCHAR(10)  NOT NULL,   -- 'photo' | 'video'
  `created_at` DATETIME     DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  FOREIGN KEY (`user_id`) REFERENCES `user`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Comments
CREATE TABLE IF NOT EXISTS `comment` (
  `id`         INT      NOT NULL AUTO_INCREMENT,
  `user_id`    INT      NOT NULL,
  `post_id`    INT      NOT NULL,
  `body`       TEXT     NOT NULL,
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  FOREIGN KEY (`user_id`) REFERENCES `user`(`id`) ON DELETE CASCADE,
  FOREIGN KEY (`post_id`) REFERENCES `post`(`id`)  ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Likes (unique per user+post)
CREATE TABLE IF NOT EXISTS `like` (
  `id`      INT NOT NULL AUTO_INCREMENT,
  `user_id` INT NOT NULL,
  `post_id` INT NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_like` (`user_id`, `post_id`),
  FOREIGN KEY (`user_id`) REFERENCES `user`(`id`) ON DELETE CASCADE,
  FOREIGN KEY (`post_id`) REFERENCES `post`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
