-- Run as MySQL root (do NOT use < file.sql or the prompt won't accept your password):
--   $ mysql -u root -p
--   mysql> source /home/amalusudhakaran/Goal Q1/ChatApp/backend/setup_mysql.sql
--   mysql> exit
-- Creates database and user for Django ChatApp

CREATE DATABASE IF NOT EXISTS chatapp_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'django_user'@'localhost' IDENTIFIED BY 'Test@123';
GRANT ALL PRIVILEGES ON chatapp_db.* TO 'django_user'@'localhost';

CREATE USER IF NOT EXISTS 'django_user'@'127.0.0.1' IDENTIFIED BY 'Test@123';
GRANT ALL PRIVILEGES ON chatapp_db.* TO 'django_user'@'127.0.0.1';

FLUSH PRIVILEGES;
