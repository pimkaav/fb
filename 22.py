CREATE DATABASE IF NOT EXISTS shoes;
USE shoes;

CREATE TABLE IF NOT EXISTS Roles(
    role_id INT PRIMARY KEY AUTO_INCREMENT,
    role_name VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS Users(
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(100) NOT NULL,
    passw VARCHAR(100) NOT NULL,
    last_name VARCHAR(100),
    first_name VARCHAR(100),
    patronymic VARCHAR(100),
    role_id INT,
    FOREIGN KEY (role_id) REFERENCES Roles(role_id)
);

CREATE TABLE IF NOT EXISTS Categories(
    category_id INT PRIMARY KEY AUTO_INCREMENT,
    `name` VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS Manufacturers(
    manufacture_id INT PRIMARY KEY AUTO_INCREMENT,
    `name` VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS Suppliers(
    supplier_id INT PRIMARY KEY AUTO_INCREMENT,
    `name` VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS Products(
    product_id INT PRIMARY KEY AUTO_INCREMENT,
    `name` VARCHAR(100),
    category_id INT,
    `description` TEXT,
    manufacture_id INT,
    supplier_id INT,
    price DECIMAL(10, 2),
    unit VARCHAR(50) DEFAULT "шт",
    quantity INT,
    discount DECIMAL(5, 2) DEFAULT 0.00,
    image_path VARCHAR(255),
    FOREIGN KEY (category_id) REFERENCES Categories(category_id),
    FOREIGN KEY (manufacture_id) REFERENCES Manufacturers(manufacture_id),
    FOREIGN KEY (supplier_id) REFERENCES Suppliers(supplier_id)
);

CREATE TABLE IF NOT EXISTS Status(
    status_id INT PRIMARY KEY AUTO_INCREMENT,
    `name` VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS Orders(
    order_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    status_id INT,
    `address` TEXT NOT NULL,
    order_date DATE DEFAULT (CURRENT_DATE),
    issue_date DATE,
    FOREIGN KEY (user_id) REFERENCES Users(user_id),
    FOREIGN KEY (status_id) REFERENCES Status(status_id)
);

CREATE TABLE IF NOT EXISTS OrderItems(
    item_id INT PRIMARY KEY AUTO_INCREMENT,
    order_id INT,
    product_id INT,
    quantity INT,
    FOREIGN KEY (order_id) REFERENCES Orders(order_id),
    FOREIGN KEY (product_id) REFERENCES Products(product_id)
);

CREATE TABLE IF NOT EXISTS Payment(
    pay_id INT PRIMARY KEY AUTO_INCREMENT,
    order_id INT,
    pay_method VARCHAR(100),
    FOREIGN KEY (order_id) REFERENCES Orders(order_id)
);

INSERT INTO Roles (role_name) VALUES
("admin"),
("manager"),
("client");

INSERT INTO Users (username, passw, last_name, first_name, patronymic, role_id) VALUES
("admin", "admin", "Абакаров", "Магомед", "Камильевич", 1),
("manager", "manager", "Михаш", "Михаил", "Романович", 2),
("client", "client", "Пучков", "Максим", "Ильич", 3);

INSERT INTO Status (status_id, name) VALUES
(1, 'Новый'),
(2, 'В обработке'),
(3, 'Выдан'),
(4, 'Отменён');

INSERT INTO Categories (name) VALUES
("Туфли"),
("Кроссовки"),
("Сапоги");

INSERT INTO Manufacturers (name) VALUES
("Palermo"),
("Adidas"),
("ECCO");

INSERT INTO Suppliers (name) VALUES
("Италия"),
("Германия"),
("США");

INSERT INTO Products (name, category_id, manufacture_id, supplier_id, price, quantity, discount, image_path) VALUES
("Palermo White", 1, 1, 1, 13000.00, 5, 8.00, "images/palermo.jpg"),
("Adidas Black Row", 2, 2, 2, 7800.00, 12, 0.00, "images/black_row.jpg"),
("ECCO Winter", 3, 3, 3, 35000.00, 1, 35.00, "images/ecco.jpg");