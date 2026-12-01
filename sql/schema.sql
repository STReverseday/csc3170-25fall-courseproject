CREATE DATABASE IF NOT EXISTS visitor_management_system;
USE visitor_management_system;

DROP TABLE IF EXISTS Reservations;
DROP TABLE IF EXISTS Users;
DROP TABLE IF EXISTS Administrators;


CREATE TABLE Administrators (
    Admin_ID INT PRIMARY KEY AUTO_INCREMENT,
    Account_Name VARCHAR(50) UNIQUE NOT NULL,
    Password_Hash VARCHAR(255) NOT NULL,
    Name VARCHAR(100) NOT NULL,
    Email VARCHAR(100) UNIQUE
) ;


CREATE TABLE Users (
    User_ID INT PRIMARY KEY AUTO_INCREMENT,
    User_Name VARCHAR(100) NOT NULL,
    Phone_Number VARCHAR(15) UNIQUE NOT NULL,
    Affiliation VARCHAR(100),
    Password_Hash VARCHAR(255) NOT NULL,
    Registration_Date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ;


CREATE TABLE Reservations (
    Reservation_ID INT PRIMARY KEY AUTO_INCREMENT,
    User_ID INT NOT NULL,
    Scheduled_Date DATE NOT NULL,
    Scheduled_Time TIME NOT NULL,
    Location VARCHAR(100) NOT NULL,
    Purpose TEXT NOT NULL,
    Status VARCHAR(20) NOT NULL DEFAULT 'Pending', 
    Submission_Date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    Admin_Decision_ID INT, 
    Decision_Date DATETIME, 
    FOREIGN KEY (User_ID) 
        REFERENCES Users(User_ID)
        ON DELETE CASCADE, 
        
    FOREIGN KEY (Admin_Decision_ID) 
        REFERENCES Administrators(Admin_ID)
        ON DELETE SET NULL 
) ;


INSERT INTO Administrators (Account_Name, Password_Hash, Name, Email)
VALUES 
(
    'admin001', 
    '$2b$12$U4ChMkI1mpuTfekUJizlgeQEJqVEfZ3pVUbbY/ZZpjTkpe6Foo8Xe', 
    'Alice', 
    'alice.manager@vms.com'
),
(
    'admin002', 
    '$2b$12$kHgmeZCfeMCBq9bb.W5uw.8kOqPiAGVH4/CNHRUBMq1tqWN6dr6s6', 
    'Bob', 
    'bob.staff@vms.com'
),
(
    'admin003', 
    '$2b$12$zt.bI2uCE1Wx9hGipuYgnO3ZDORKr2gnSL29uHj9Q9djQF.ASThVy', 
    'Charlie', 
    'charlie.team@vms.com'
);


INSERT INTO Users (User_Name, Phone_Number, Affiliation, Password_Hash)
VALUES 
(
    'DU XUANLE', 
    '17858588463', 
    'CUHK(SZ)', 
    '$2b$12$mNbcH0m559GATbfbPNPBJeD7YK.TJsBGsyN5t7VlwRVe8kZqA7gnu'
),
(
    'Alice Smith', 
    '13800138001', 
    'CUHK(SZ) Parent', 
    '$2b$12$QimaNQPFPB99najKIhAA4ux1uGklRj30ECBU.D7QUClOlwNWK9XXy'
),
(
    'Bob Johnson', 
    '13800138002', 
    'Alumni', 
    '$2b$12$xM1DxpxXtNsqIVYR8ZQosuqJlQYjb4g7L1Y4Y1j3gSugxkpkJSDHC'
),
(
    'Charlie Lee', 
    '13912345678', 
    'Partner Company', 
    '$2b$12$/B03Cz81d14o/d3KJGSiwus/y7oAaK5fQCYsezBXAONaP2K9dqHJO'
),
(
    'David Wang', 
    '13788889999', 
    'Temp Visitor', 
    '$2b$12$aiWkq19e35RRmhIFNxtsnOOQpzNMuwONlpxugJ5motmmRBu5LJWU6'
),
(
    'Emily Chen', 
    '13601234567', 
    'CUHK(SZ) Parent', 
    '$2b$12$nZOjzS5WYwUyyHM1Zc7SAuj26dlWuJtArN72AgF/4mMTq6HWSrurW'
),
(
    'Frank Liu', 
    '18610012002', 
    'Alumni', 
    '$2b$12$ISUlmtgr3nbRGLSUZKIj/uwihcHKthH9jg2iXF1OApO1rqMpB1KEe'
),
(
    'Grace Zhang', 
    '15901010101', 
    'Partner Company', 
    '$2b$12$EDQ3tpqlG5ccSbSCJ.uAu.nrvPRLcAfOwCE2oERo7nIHepnTk1FXW'
),
(
    'Henry Wu', 
    '13579246810', 
    'Temp Visitor', 
    '$2b$12$B2hH46fZUWUdSu1c8ax.1.gYZysLopRyWEfKr6vQvnRzq1D6wY/AK'
),
(
    'Ivy Zhao', 
    '13312341234', 
    'CUHK(SZ) Parent', 
    '$2b$12$UT7vuBo68d7rwA.4rmW0Nuxw9yH2Fu4.25NnvMEWewIg4xPALz0EG'
),
(
    'Jack Qian', 
    '18888888888', 
    'Alumni', 
    '$2b$12$p1IZ.f.U1qul4XXbBqatgeyL4UBbs2GR13vZH3Ae8eczvXyfTE8NW'
);



INSERT INTO Reservations (User_ID, Scheduled_Date, Scheduled_Time, Location, Purpose, Submission_Date)
VALUES 

(1, '2026-11-23', '10:00:00', 'Library', 'Campus Tour', '2025-11-21 08:30:00'),
(2, '2026-11-23', '11:00:00', 'TA', 'Meeting with Professor', '2025-11-21 09:15:00'),
(3, '2026-11-23', '14:00:00', 'Student Center', 'Alumni Visit', '2025-11-21 10:00:00'),
(5, '2026-11-23', '15:00:00', 'Student Center', 'Visit', '2025-11-23 13:00:00'),

(4, '2026-11-24', '09:00:00', 'TxC', 'Parent Visit', '2025-11-21 11:05:00'),
(5, '2026-11-24', '10:30:00', 'Gym', 'Visit Facility', '2025-11-21 12:00:00'),
(6, '2026-11-24', '15:00:00', 'Chengdao', 'Meeting', '2025-11-22 08:10:00'),
(7, '2026-11-24', '16:00:00', 'Shaw', 'Event Setup', '2025-11-22 09:30:00'),
(4, '2026-11-24', '10:00:00', 'Library', 'Campus Tour', '2025-11-23 12:00:00'),

(8, '2026-11-25', '09:30:00', 'Library', 'Research', '2025-11-22 10:15:00'),
(9, '2026-11-25', '10:00:00', 'zhixin', 'Campus Tour', '2025-11-22 11:00:00'),
(10, '2026-11-25', '11:00:00', 'TB', 'Meeting', '2025-11-22 12:00:00'),
(1, '2026-11-25', '14:00:00', 'Daoyuan', 'Parent Visit', '2025-11-23 09:00:00'),
(2, '2026-11-25', '15:00:00', 'TC', 'Alumni Visit', '2025-11-23 10:00:00'),
(3, '2026-11-25', '16:30:00', 'TD', 'Meeting', '2025-11-23 11:00:00');


INSERT INTO Reservations (User_ID, Scheduled_Date, Scheduled_Time, Location, Purpose, Status, Submission_Date, Admin_Decision_ID, Decision_Date)
VALUES 
(1, '2025-11-21', '10:00:00', 'Library', 'Research', 'Approved', '2025-11-19 10:00:00', 1, '2025-11-19 14:00:00'),
(2, '2025-11-21', '11:00:00', 'TA', 'Meeting', 'Approved', '2025-11-19 11:00:00', 2, '2025-11-19 15:00:00'),
(3, '2025-11-21', '12:00:00', 'Student Center', 'Alumni Event', 'Approved', '2025-11-19 12:00:00', 3, '2025-11-20 09:00:00'),
(4, '2025-11-21', '14:00:00', 'TxC', 'Parent Visit', 'Denied', '2025-11-20 08:00:00', 1, '2025-11-20 10:00:00'),
(5, '2025-11-21', '15:00:00', 'Gym', 'Facility Tour', 'Approved', '2025-11-20 09:00:00', 2, '2025-11-20 11:00:00'),
(3, '2025-11-21', '09:00:00', 'Library', 'Alumni Visit', 'Denied', '2025-11-20 14:00:00', 1, '2025-11-20 16:00:00'),
(6, '2025-11-22', '09:00:00', 'Chengdao', 'Meeting', 'Approved', '2025-11-20 10:00:00', 3, '2025-11-20 12:00:00'),
(7, '2025-11-22', '10:00:00', 'Shaw', 'Lecture', 'Approved', '2025-11-20 11:00:00', 1, '2025-11-20 13:00:00'),
(8, '2025-11-22', '11:00:00', 'Library', 'Study', 'Denied', '2025-11-20 12:00:00', 2, '2025-11-20 14:00:00'),
(9, '2025-11-22', '13:00:00', 'zhixin', 'Campus Tour', 'Approved', '2025-11-21 08:00:00', 3, '2025-11-21 10:00:00'),
(10, '2025-11-22', '14:00:00', 'TB', 'Interview', 'Approved', '2025-11-21 09:00:00', 1, '2025-11-21 11:00:00'),
(1, '2025-11-22', '15:00:00', 'Daoyuan', 'Parent Visit', 'Approved', '2025-11-21 10:00:00', 2, '2025-11-21 12:00:00'),
(2, '2025-11-22', '16:00:00', 'TC', 'Meeting', 'Approved', '2025-11-21 11:00:00', 3, '2025-11-21 13:00:00'),
(4, '2025-11-22', '10:30:00', 'TD', 'Campus Tour', 'Approved', '2025-11-21 12:00:00', 2, '2025-11-21 14:00:00'),
(5, '2025-11-22', '11:30:00', 'Student Center', 'Visit', 'Approved', '2025-11-21 13:00:00', 3, '2025-11-21 15:00:00'),


(6, '2026-11-23', '10:00:00', 'Library', 'Research', 'Approved', '2025-11-21 14:00:00', 1, '2025-11-22 09:00:00'),
(7, '2026-11-23', '11:00:00', 'TA', 'Meeting', 'Denied', '2025-11-21 15:00:00', 2, '2025-11-22 10:00:00'),
(8, '2026-11-23', '14:00:00', 'Student Center', 'Alumni Event', 'Approved', '2025-11-21 16:00:00', 3, '2025-11-22 11:00:00'),
(9, '2026-11-24', '09:00:00', 'TxC', 'Parent Visit', 'Approved', '2025-11-22 08:00:00', 1, '2025-11-22 12:00:00'),
(10, '2026-11-24', '10:00:00', 'Gym', 'Facility Tour', 'Approved', '2025-11-22 09:00:00', 2, '2025-11-22 13:00:00'),
(1, '2026-11-24', '15:00:00', 'Chengdao', 'Meeting', 'Denied', '2025-11-22 10:00:00', 3, '2025-11-22 14:00:00'),
(2, '2026-11-25', '09:00:00', 'Shaw', 'Lecture', 'Approved', '2025-11-23 08:00:00', 1, '2025-11-23 10:00:00'),
(3, '2026-11-25', '10:00:00', 'Library', 'Study', 'Approved', '2025-11-23 09:00:00', 2, '2025-11-23 11:00:00'),
(4, '2026-11-25', '13:00:00', 'zhixin', 'Campus Tour', 'Denied', '2025-11-23 10:00:00', 3, '2025-11-23 12:00:00'),
(5, '2026-11-25', '14:00:00', 'TB', 'Interview', 'Approved', '2025-11-23 11:00:00', 1, '2025-11-23 13:00:00');