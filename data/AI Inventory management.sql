USE InventoryDB;
GO

CREATE TABLE Users (
    user_id INT IDENTITY(1,1) PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(50) NOT NULL,
    full_name NVARCHAR(100) NOT NULL,
    role VARCHAR(20) NOT NULL,
    store_id INT NULL,
    CONSTRAINT FK_User_Store FOREIGN KEY (store_id) REFERENCES Stores(store_id)
);
-- 2. Tạo bảng Sản phẩm
CREATE TABLE Products (
    item_id INT PRIMARY KEY,
    item_name NVARCHAR(255)
);

-- 3. Tạo bảng Cửa hàng
CREATE TABLE Stores (
    store_id INT PRIMARY KEY,
    store_name NVARCHAR(255),
    location NVARCHAR(255)
);

-- 4. Tạo bảng Tồn kho
CREATE TABLE Inventory (
    store_id INT,
    item_id INT,
    current_stock INT,
    last_updated DATETIME DEFAULT GETDATE(),
    PRIMARY KEY (store_id, item_id),
    CONSTRAINT FK_Inv_Store FOREIGN KEY (store_id) REFERENCES Stores(store_id),
    CONSTRAINT FK_Inv_Product FOREIGN KEY (item_id) REFERENCES Products(item_id)
);

-- 5. Tạo bảng Dữ liệu bán hàng (Con)
CREATE TABLE SalesData (
    id INT IDENTITY(1,1) PRIMARY KEY,
    [date] DATE,
    store_id INT,
    item_id INT,
    sales_qty INT,
    CONSTRAINT FK_Sales_Store FOREIGN KEY (store_id) REFERENCES Stores(store_id),
    CONSTRAINT FK_Sales_Product FOREIGN KEY (item_id) REFERENCES Products(item_id)
);
GO
INSERT INTO Users (username, password, full_name, role, store_id) VALUES
('admin', '123', N'Giám đốc ', 'Admin', NULL),
('ql_1', '123', N'Quản lý 1', 'Manager', 1),
('ql_2', '123', N'Quản lý 2', 'Manager', 2);
GO
INSERT INTO Stores (store_id, store_name, location) VALUES
(1, N'Hà Nội - Cầu Giấy', N'Duy Tân'), (2, N'Hà Nội - Đống Đa', N'Chùa Bộc'),
(3, N'Hà Nội - Hai Bà Trưng', N'Bạch Mai'), (4, N'Đà Nẵng - Hải Châu', N'Nguyễn Văn Linh'),
(5, N'Đà Nẵng - Liên Chiểu', N'Tôn Đức Thắng'), (6, N'TP.HCM - Quận 1', N'Lê Lợi'),
(7, N'TP.HCM - Quận 7', N'Nguyễn Văn Linh'), (8, N'TP.HCM - Thủ Đức', N'Võ Văn Ngân'),
(9, N'Cần Thơ - Ninh Kiều', N'Hòa Bình'), (10, N'Hải Phòng - Hồng Bàng', N'Trần Hưng Đạo');
GO
INSERT INTO Inventory (store_id, item_id, current_stock)
SELECT s.store_id, p.item_id, ABS(CHECKSUM(NEWID())) % 151
FROM Stores s, Products p;
GO


-- 7. Tối ưu tìm kiếm
CREATE INDEX idx_sales_v2 ON SalesData(store_id, item_id, [date]);
GO