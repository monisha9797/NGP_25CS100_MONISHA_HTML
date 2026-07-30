CREATE DATABASE IF NOT EXISTS hotel_db;
USE hotel_db;

-- Guests table
CREATE TABLE IF NOT EXISTS guests (
    guest_id INT AUTO_INCREMENT PRIMARY KEY,
    guest_name VARCHAR(100) NOT NULL,
    phone VARCHAR(15),
    email VARCHAR(100),
    address TEXT,
    id_proof VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Rooms table
CREATE TABLE IF NOT EXISTS rooms (
    room_id INT AUTO_INCREMENT PRIMARY KEY,
    room_number VARCHAR(10) NOT NULL UNIQUE,
    room_type VARCHAR(30) NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    status ENUM('Available', 'Booked', 'Occupied') DEFAULT 'Available'
);

-- Bookings table
CREATE TABLE IF NOT EXISTS bookings (
    booking_id INT AUTO_INCREMENT PRIMARY KEY,
    guest_id INT NOT NULL,
    room_id INT NOT NULL,
    check_in_date DATE NOT NULL,
    check_out_date DATE NOT NULL,
    status VARCHAR(20) DEFAULT 'Booked',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (guest_id) REFERENCES guests(guest_id),
    FOREIGN KEY (room_id) REFERENCES rooms(room_id)
);

-- Billing table
CREATE TABLE IF NOT EXISTS billing (
    bill_id INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT NOT NULL,
    total_amount DECIMAL(10, 2) NOT NULL,
    payment_status VARCHAR(20) DEFAULT 'Pending',
    payment_date TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (booking_id) REFERENCES bookings(booking_id)
);

-- Housekeeping table
CREATE TABLE IF NOT EXISTS housekeeping (
    task_id INT AUTO_INCREMENT PRIMARY KEY,
    room_id INT NOT NULL,
    task_description VARCHAR(200) DEFAULT 'General Cleaning',
    status VARCHAR(20) DEFAULT 'Pending',
    assigned_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (room_id) REFERENCES rooms(room_id)
);

-- Insert sample rooms
INSERT INTO rooms (room_number, room_type, price, status) VALUES
('101', 'Single', 1500.00, 'Available'),
('102', 'Single', 1500.00, 'Available'),
('103', 'Double', 2500.00, 'Available'),
('201', 'Double', 2500.00, 'Available'),
('202', 'Suite', 5000.00, 'Available'),
('203', 'Suite', 5000.00, 'Available'),
('301', 'Deluxe', 3500.00, 'Available'),
('302', 'Deluxe', 3500.00, 'Available');