truffle compile

truffle migrate --network development


CREATE DATABASE voting_system;
USE voting_system;


CREATE TABLE admin (
    id INT PRIMARY KEY AUTO_INCREMENT,
    email VARCHAR(255) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL
);


INSERT INTO admin (email, password) VALUES ('admin', 'admin');


CREATE TABLE candidates (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(255) NOT NULL,
    picture VARCHAR(255),
    dob DATE,
    place VARCHAR(255),
    ward_name VARCHAR(255),
    party_name VARCHAR(255),
    party_photo VARCHAR(255)
);


CREATE TABLE voters (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    place VARCHAR(255),
    uid_number VARCHAR(50) UNIQUE NOT NULL,
    face_encoding LONGBLOB,
    image_path VARCHAR(255)
);


CREATE TABLE votes (
    id INT PRIMARY KEY AUTO_INCREMENT,
    voter_id INT NOT NULL,
    candidate_id INT NOT NULL,
    transaction_hash VARCHAR(255),
    FOREIGN KEY (voter_id) REFERENCES voters(id) ON DELETE CASCADE,
    FOREIGN KEY (candidate_id) REFERENCES candidates(id) ON DELETE CASCADE
);
