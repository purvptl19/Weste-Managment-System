
CREATE TABLE app_users (
    user_id      NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username     VARCHAR2(50)  NOT NULL UNIQUE,
    password     VARCHAR2(100) NOT NULL,   -- demo only: store hashed passwords in production
    full_name    VARCHAR2(100),
    role         VARCHAR2(20)  DEFAULT 'STAFF' CHECK (role IN ('ADMIN','STAFF')),
    created_on   DATE DEFAULT SYSDATE
);

CREATE TABLE waste_types (
    waste_id      NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    waste_name    VARCHAR2(100) NOT NULL,
    category      VARCHAR2(50)  NOT NULL,   -- e.g. Organic, Plastic, E-Waste, Hazardous
    hazard_level  VARCHAR2(20)  DEFAULT 'LOW' CHECK (hazard_level IN ('LOW','MEDIUM','HIGH'))
);

CREATE TABLE vehicles (
    vehicle_id    NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    vehicle_no    VARCHAR2(20) NOT NULL UNIQUE,
    driver_name   VARCHAR2(100) NOT NULL,
    capacity_kg   NUMBER(10,2) NOT NULL,
    status        VARCHAR2(20) DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE','MAINTENANCE','INACTIVE'))
);

CREATE TABLE collection_records (
    record_id       NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    waste_id        NUMBER NOT NULL REFERENCES waste_types(waste_id),
    vehicle_id      NUMBER REFERENCES vehicles(vehicle_id),
    location        VARCHAR2(200) NOT NULL,
    quantity_kg     NUMBER(10,2) NOT NULL,
    collection_date DATE DEFAULT SYSDATE,
    status          VARCHAR2(20) DEFAULT 'COLLECTED' CHECK (status IN ('SCHEDULED','COLLECTED','DISPOSED')),
    remarks         VARCHAR2(500)
);

CREATE TABLE disposal_records (
    disposal_id      NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    record_id        NUMBER NOT NULL REFERENCES collection_records(record_id),
    disposal_method  VARCHAR2(50) NOT NULL,  -- e.g. Landfill, Recycling, Incineration, Composting
    disposal_site    VARCHAR2(200),
    disposal_date    DATE DEFAULT SYSDATE
);

INSERT INTO app_users (username, password, full_name, role) VALUES ('admin', 'admin123', 'System Admin', 'ADMIN');
INSERT INTO app_users (username, password, full_name, role) VALUES ('staff1', 'staff123', 'Field Staff One', 'STAFF');

INSERT INTO waste_types (waste_name, category, hazard_level) VALUES ('Household Garbage', 'Organic', 'LOW');
INSERT INTO waste_types (waste_name, category, hazard_level) VALUES ('Plastic Bottles', 'Plastic', 'LOW');
INSERT INTO waste_types (waste_name, category, hazard_level) VALUES ('Used Batteries', 'E-Waste', 'HIGH');
INSERT INTO waste_types (waste_name, category, hazard_level) VALUES ('Medical Waste', 'Hazardous', 'HIGH');

INSERT INTO vehicles (vehicle_no, driver_name, capacity_kg, status) VALUES ('WM-TRK-01', 'Ramesh Kumar', 2000, 'ACTIVE');
INSERT INTO vehicles (vehicle_no, driver_name, capacity_kg, status) VALUES ('WM-TRK-02', 'Suresh Patil', 1500, 'ACTIVE');

COMMIT;
