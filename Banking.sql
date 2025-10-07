-- Create the database 'banking' if it doesn't exist
CREATE DATABASE IF NOT EXISTS banking;

-- Use the 'banking' database
USE banking;

-- Create 'users' table
CREATE TABLE IF NOT EXISTS users (
    UserID INT AUTO_INCREMENT PRIMARY KEY,
    Username VARCHAR(50) NOT NULL UNIQUE,
    Password VARCHAR(50) NOT NULL,
    Balance DOUBLE DEFAULT 1000
);

-- Create 'transactions' table to store transaction history
CREATE TABLE IF NOT EXISTS transactions (
    TransactionID INT AUTO_INCREMENT PRIMARY KEY,
    UserID INT,
    Type VARCHAR(50),
    Amount DOUBLE,
    Timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (UserID) REFERENCES users(UserID) ON DELETE CASCADE
);
INSERT INTO users (Username, Password, Balance) VALUES ('pranesh', '123', 100000);
INSERT INTO users (Username, Password, Balance) VALUES ('apsar', '456', 20000);
INSERT INTO users (Username, Password, Balance) VALUES ('siva', '789', 15000);
