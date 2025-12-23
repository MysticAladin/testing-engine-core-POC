-- Create users table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    is_admin BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create events table
CREATE TABLE IF NOT EXISTS events (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    event_date TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create enrollments table
CREATE TYPE enrollment_status AS ENUM ('pending', 'approved', 'rejected');

CREATE TABLE IF NOT EXISTS enrollments (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    event_id INTEGER NOT NULL REFERENCES events(id) ON DELETE CASCADE,
    status enrollment_status DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, event_id)
);

-- Create index for faster queries
CREATE INDEX idx_enrollments_user_id ON enrollments(user_id);
CREATE INDEX idx_enrollments_event_id ON enrollments(event_id);
CREATE INDEX idx_enrollments_status ON enrollments(status);

-- Insert seed data

-- Admin user (password: admin123)
INSERT INTO users (email, password_hash, is_admin) VALUES 
('admin@example.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYIr.Njb5i6', TRUE);

-- Regular user (password: user123)
INSERT INTO users (email, password_hash, is_admin) VALUES 
('user@example.com', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', FALSE);

-- Sample events
INSERT INTO events (name, description, event_date) VALUES 
('Tech Conference 2025', 'Annual technology conference featuring latest trends in software development', '2025-12-15 09:00:00'),
('Python Workshop', 'Hands-on workshop covering advanced Python programming techniques', '2025-12-20 14:00:00'),
('DevOps Meetup', 'Monthly meetup for DevOps professionals to share knowledge and experiences', '2025-12-10 18:00:00'),
('AI & Machine Learning Summit', 'Explore the future of AI and machine learning with industry experts', '2026-01-15 10:00:00');

-- Sample enrollments
INSERT INTO enrollments (user_id, event_id, status) VALUES 
(2, 1, 'approved'),
(2, 2, 'pending');
