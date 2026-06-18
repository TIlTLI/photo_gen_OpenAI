CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    chat_id BIGINT NOT NULL UNIQUE,
    username VARCHAR(50) NOT NULL UNIQUE,
    first_name VARCHAR(50) NOT NULL,  -- Removed UNIQUE
    generation_number INT DEFAULT 0,  -- Optional default value
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE processed_payments (
    payment_id TEXT PRIMARY KEY,
    user_id INTEGER,
    amount REAL
);