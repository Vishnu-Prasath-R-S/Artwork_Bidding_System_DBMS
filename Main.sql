

-- FULL corrected SQL script: schema + data + Review-3 objects (CLI-safe)

-- Drop DB if exists and recreate fresh

DROP DATABASE IF EXISTS Art_Bidding;

CREATE DATABASE Art_Bidding;

USE Art_Bidding;

-- =========================

-- BASE TABLES (DDL)

-- =========================

CREATE TABLE Buyer (

BuyerID INT PRIMARY KEY AUTO_INCREMENT,

Fname VARCHAR(50) NOT NULL,

Mname VARCHAR(50),

Lname VARCHAR(50) NOT NULL,

ContactNumber VARCHAR(15) UNIQUE NOT NULL

);

CREATE TABLE Artist (

ArtistID INT PRIMARY KEY AUTO_INCREMENT,

Fname VARCHAR(50) NOT NULL,

Mname VARCHAR(50),

Lname VARCHAR(50) NOT NULL,

Bio TEXT,

ContactNumber VARCHAR(15) UNIQUE NOT NULL

);

CREATE TABLE Organiser (

OrganiserID INT PRIMARY KEY AUTO_INCREMENT,

Name VARCHAR(100) NOT NULL,

ContactInfo VARCHAR(100) NOT NULL

);

-- Artwork includes AuctionStatus (open/closed) default 'open'

CREATE TABLE Artwork (

ArtworkID INT PRIMARY KEY AUTO_INCREMENT,

Title VARCHAR(100) NOT NULL,

Medium VARCHAR(50) NOT NULL,

ArtworkType ENUM('Painting','Sculpture','Digital','Other') NOT NULL,

Description TEXT,

Year INT CHECK (Year > 1800 AND Year <= 2025),

ArtistID INT,

AuctionStatus ENUM('open','closed') NOT NULL DEFAULT 'open',

FOREIGN KEY (ArtistID) REFERENCES Artist(ArtistID)

ON DELETE SET NULL

ON UPDATE CASCADE

);

CREATE TABLE Exhibition (

ExhibitionID INT PRIMARY KEY AUTO_INCREMENT,

Name VARCHAR(100) NOT NULL,

StartDate DATE NOT NULL,

EndDate DATE NOT NULL,

Location_City VARCHAR(50) NOT NULL,

Location_State VARCHAR(50) NOT NULL,

Location_Country VARCHAR(50) NOT NULL DEFAULT 'India',

Location_PostalCode VARCHAR(15),

Location_Street VARCHAR(100),

Location_BuildingNo VARCHAR(20),

Location_BuildingName VARCHAR(100),

OrganiserID INT NOT NULL,

FOREIGN KEY (OrganiserID) REFERENCES Organiser(OrganiserID)

ON DELETE CASCADE

ON UPDATE CASCADE,

CONSTRAINT chk_exhibition_dates CHECK (EndDate >= StartDate)

);

CREATE TABLE Exhibition_Displays_Artwork (

ExhibitionID INT NOT NULL,

ArtworkID INT NOT NULL,

Year INT CHECK (Year > 1800 AND Year <= 2025),

StartPrice DECIMAL(12,2) DEFAULT 1000 CHECK (StartPrice >= 1000),

PRIMARY KEY (ExhibitionID, ArtworkID),

FOREIGN KEY (ExhibitionID) REFERENCES Exhibition(ExhibitionID)

ON DELETE CASCADE

ON UPDATE CASCADE,

FOREIGN KEY (ArtworkID) REFERENCES Artwork(ArtworkID)

ON DELETE CASCADE

ON UPDATE CASCADE

);

CREATE TABLE Bid (

BidID INT PRIMARY KEY AUTO_INCREMENT,

BidAmount DECIMAL(12,2) NOT NULL CHECK (BidAmount > 0),

BidTime DATETIME NOT NULL,

BuyerID INT NOT NULL,

ArtworkID INT NOT NULL,

FOREIGN KEY (BuyerID) REFERENCES Buyer(BuyerID)

ON DELETE CASCADE

ON UPDATE CASCADE,

FOREIGN KEY (ArtworkID) REFERENCES Artwork(ArtworkID)

ON DELETE CASCADE

ON UPDATE CASCADE

);

-- Helper tables (auction status + winners)

CREATE TABLE IF NOT EXISTS Artwork_Auction_Status (

ArtworkID INT PRIMARY KEY,

HighestBid DECIMAL(12,2) DEFAULT 0 NOT NULL,

HighestBidderID INT DEFAULT NULL,

LastBidTime DATETIME DEFAULT NULL,

FOREIGN KEY (ArtworkID) REFERENCES Artwork(ArtworkID) ON DELETE CASCADE ON UPDATE CASCADE,

FOREIGN KEY (HighestBidderID) REFERENCES Buyer(BuyerID) ON DELETE SET NULL ON UPDATE CASCADE

);

CREATE TABLE IF NOT EXISTS AuctionWinner (

WinnerID INT PRIMARY KEY AUTO_INCREMENT,

ArtworkID INT NOT NULL,

BuyerID INT NOT NULL,

WinningAmount DECIMAL(12,2) NOT NULL,

ClosedAt DATETIME NOT NULL,

FOREIGN KEY (ArtworkID) REFERENCES Artwork(ArtworkID) ON DELETE CASCADE ON UPDATE CASCADE,

FOREIGN KEY (BuyerID) REFERENCES Buyer(BuyerID) ON DELETE CASCADE ON UPDATE CASCADE

);

-- =========================

-- SAMPLE DATA (DML)

-- =========================

INSERT INTO Buyer (BuyerID, Fname, Mname, Lname, ContactNumber) VALUES

(1, 'Ram', 'Chandra', 'Sharma', '9123456789'),

(2, 'Niya', 'Elizabeth', 'George', '9234567890'),

(3, 'Neha', NULL, 'Patel', '9345678901'),

(4, 'Aman', 'K', 'Shah', '9456789012'),

(5, 'Isha', 'R', 'Gupta', '9567890123'),

(6, 'Rohan', NULL, 'Das', '9678901234'),

(7, 'Sana', 'L', 'Khan', '9789012345'),

(8, 'Arjun', 'M', 'Raj', '9890123456'),

(9, 'Priya', 'S', 'Mehta', '9991234567'),

(10, 'Karan', NULL, 'Singh', '9101234567');

INSERT INTO Artist (ArtistID, Fname, Mname, Lname, Bio, ContactNumber) VALUES

(1, 'Anjali', 'S', 'Rao', 'Contemporary artist', '9988776655'),

(2, 'Vivek', 'K', 'Singh', 'Landscape painter', '8877665544'),

(3, 'Meera', NULL, 'Patil', 'Sculptor', '7766554433'),

(4, 'Ramesh', 'D', 'Menon', 'Digital artist', '6655443322'),

(5, 'Simran', 'T', 'Kaur', 'Watercolor expert', '5544332211'),

(6, 'Nikhil', 'A', 'Shah', 'Abstract art', '4433221100'),

(7, 'Priyanka', 'L', 'Das', 'Portraits', '3322110099'),

(8, 'Saurabh', 'V', 'Reddy', 'Modern art', '2211009988'),

(9, 'Kavita', NULL, 'Joshi', 'Sculpture and installations', '1100998877'),

(10, 'Rahul', 'M', 'Iyer', 'Experimental art', '0099887766');

INSERT INTO Organiser (OrganiserID, Name, ContactInfo) VALUES

(1, 'ArtHub', 'contact@arthub.org'),

(2, 'Gallery 101', 'info@gallery101.com'),

(3, 'CurateNow', 'support@curatenow.net'),

(4, 'ExhibitPro', 'hello@exhibitpro.com'),

(5, 'ArtSpace', 'contact@artspace.in'),

(6, 'CreativeVibes', 'help@creativevibes.com'),

(7, 'Vista Arts', 'info@vistaarts.org'),

(8, 'CanvasWorld', 'contact@canvasworld.net'),

(9, 'Palette Point', 'support@palettepoint.com'),

(10, 'StudioFive', 'info@studiofive.in');

INSERT INTO Artwork (ArtworkID, Title, Medium, ArtworkType, Description, Year, ArtistID, AuctionStatus) VALUES

(1, 'Sunset Glow', 'Oil', 'Painting', 'A beautiful sunset over hills', 2023, 1, 'open'),

(2, 'Rustic Charm', 'Clay', 'Sculpture', 'Modern rustic clay sculpture', 2022, 3, 'open'),

(3, 'Neon Dreams', 'Digital', 'Digital', 'Futuristic digital art piece', 2024, 4, 'open'),

(4, 'Bloom', 'Watercolor', 'Painting', 'Watercolor of blooming flowers', 2022, 5, 'open'),

(5, 'Silent Night', 'Acrylic', 'Painting', 'Abstract acrylic art', 2021, 2, 'open'),

(6, 'Urban Flow', 'Spray Paint', 'Painting', 'Street urban art', 2020, 6, 'open'),

(7, 'Faces of India', 'Oil', 'Painting', 'Portrait collection', 2023, 7, 'open'),

(8, 'Waves', 'Metal', 'Sculpture', 'Metal sculpture resembling ocean waves', 2021, 8, 'open'),

(9, 'Color Burst', 'Acrylic', 'Painting', 'Vivid colors abstract art', 2024, 9, 'open'),

(10, 'Digital Maze', 'Digital', 'Digital', 'Complex digital maze art piece', 2025, 10, 'open');

INSERT INTO Exhibition (ExhibitionID, Name, StartDate, EndDate, Location_City, Location_State, Location_Country, Location_PostalCode, Location_Street, Location_BuildingNo, Location_BuildingName, OrganiserID) VALUES

(1, 'Annual Art Show', '2025-01-10', '2025-02-05', 'Bangalore', 'Karnataka', 'India', '560001', 'MG Road', '15', 'Leela Palace', 1),

(2, 'Monsoon Exhibition', '2025-06-01', '2025-06-20', 'Mumbai', 'Maharashtra', 'India', '400012', 'Colaba Causeway', '101', 'SeaView Gallery', 3),

(3, 'Digital Showcase', '2025-09-05', '2025-09-25', 'Delhi', 'Delhi', 'India', '110007', 'Khan Market', '7', NULL, 4),

(4, 'Sculpture Fest', '2025-03-15', '2025-03-30', 'Hyderabad', 'Telangana', 'India', '500081', 'Banjara Hills', '221B', 'Shilpakala Vedika', 2),

(5, 'Spring Collection', '2025-04-10', '2025-04-30', 'Chennai', 'Tamil Nadu', 'India', '600006', 'T Nagar', '12B', 'Forum Art Gallery', 5),

(6, 'Modern Arts Week', '2025-07-11', '2025-07-25', 'Kochi', 'Kerala', 'India', '682001', 'Marine Drive', '5', 'Sea Pearl', 6),

(7, 'Portrait Parade', '2025-05-05', '2025-05-20', 'Pune', 'Maharashtra', 'India', '411001', 'FC Road', '22', 'Art Loft', 7),

(8, 'Sculpture Symposium', '2025-08-10', '2025-08-30', 'Chandigarh', 'Punjab', 'India', '160017', 'Sector 17', '10', 'Gallery One', 8),

(9, 'Color Fest', '2025-10-01', '2025-10-15', 'Ahmedabad', 'Gujarat', 'India', '380009', 'Ashram Road', '8', 'Color Gallery', 9),

(10, 'Digital Dreams', '2025-11-01', '2025-11-25', 'Bhubaneswar', 'Odisha', 'India', '751001', 'Sachivalaya Marg', '3', 'Dream Hub', 10);

INSERT INTO Bid (BidID, BidAmount, BidTime, BuyerID, ArtworkID) VALUES

(1, 24500.00, '2025-01-11 10:15:00', 2, 1),

(2, 21000.00, '2025-01-12 09:30:00', 1, 2),

(3, 18500.75, '2025-01-13 18:00:00', 5, 3),

(4, 31000.00, '2025-01-14 14:40:00', 3, 1),

(5, 15500.00, '2025-01-15 11:55:25', 4, 5),

(6, 20000.00, '2025-01-16 12:00:00', 6, 6),

(7, 27000.00, '2025-01-17 14:20:00', 7, 7),

(8, 22000.00, '2025-01-18 16:45:00', 8, 8),

(9, 18000.00, '2025-01-19 10:10:00', 9, 9),

(10, 30000.00, '2025-01-20 09:40:00', 10, 10);

INSERT INTO Exhibition_Displays_Artwork (ExhibitionID, ArtworkID, Year, StartPrice) VALUES

(1, 1, 2023, 10000.00),

(1, 2, 2022, 12000.00),

(2, 3, 2024, 18000.00),

(3, 4, 2022, 11500.00),

(4, 5, 2021, 14000.00),

(5, 6, 2020, 16000.00),

(6, 7, 2023, 13000.00),

(7, 8, 2021, 12500.00),

(8, 9, 2024, 13500.00),

(9, 10, 2025, 15000.00);

-- Ensure all artworks have AuctionStatus open (already set on insert above),

-- but set again to be safe when re-running script

UPDATE Artwork SET AuctionStatus = 'open';

-- =========================

-- REVIEW-3: FUNCTION / PROCEDURES / TRIGGERS

-- (DELIMITER blocks are CLI-friendly)

-- =========================

-- FUNCTION: get_highest_bid

DELIMITER $$

CREATE FUNCTION get_highest_bid(pArtworkID INT)

RETURNS DECIMAL(12,2)

DETERMINISTIC

BEGIN

DECLARE v_max DECIMAL(12,2);

SELECT IFNULL(MAX(BidAmount), 0) INTO v_max FROM Bid WHERE ArtworkID = pArtworkID;

RETURN v_max;

END $$

DELIMITER ;

-- PROCEDURE: place_bid (checks auction open + min price)

DELIMITER $$

CREATE PROCEDURE place_bid(

IN pBuyerID INT,

IN pArtworkID INT,

IN pAmount DECIMAL(12,2)

)

BEGIN

DECLARE v_curr_max DECIMAL(12,2) DEFAULT 0;

DECLARE v_start_price DECIMAL(12,2) DEFAULT 0;

DECLARE v_allowed_min DECIMAL(12,2);

DECLARE v_status VARCHAR(10) DEFAULT 'open';

DECLARE v_msg VARCHAR(255);

SELECT IFNULL(AuctionStatus, 'closed') INTO v_status FROM Artwork WHERE ArtworkID = pArtworkID;

IF v_status = 'closed' THEN

SET v_msg = 'Sorry — auction closed. Better luck next time.';

SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = v_msg;

END IF;

SELECT IFNULL(MAX(BidAmount), 0) INTO v_curr_max FROM Bid WHERE ArtworkID = pArtworkID;

SELECT IFNULL(MAX(StartPrice), 0) INTO v_start_price FROM Exhibition_Displays_Artwork WHERE ArtworkID = pArtworkID;

SET v_allowed_min = GREATEST(v_curr_max, v_start_price);

IF pAmount <= v_allowed_min THEN

SET v_msg = CONCAT('Bid too low. Minimum must be greater than ', FORMAT(v_allowed_min, 2));

SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = v_msg;

ELSE

INSERT INTO Bid (BidAmount, BidTime, BuyerID, ArtworkID)

VALUES (pAmount, NOW(), pBuyerID, pArtworkID);



IF EXISTS (SELECT 1 FROM Artwork_Auction_Status WHERE ArtworkID = pArtworkID) THEN

  UPDATE Artwork_Auction_Status

    SET HighestBid = pAmount, HighestBidderID = pBuyerID, LastBidTime = NOW()

    WHERE ArtworkID = pArtworkID;

ELSE

  INSERT INTO Artwork_Auction_Status (ArtworkID, HighestBid, HighestBidderID, LastBidTime)

    VALUES (pArtworkID, pAmount, pBuyerID, NOW());

END IF;

END IF;

END $$

DELIMITER ;

-- TRIGGER: BEFORE INSERT ON Bid (checks closed + min)

DELIMITER $$

CREATE TRIGGER trg_bid_before_insert

BEFORE INSERT ON Bid

FOR EACH ROW

BEGIN

DECLARE v_max DECIMAL(12,2) DEFAULT 0;

DECLARE v_start DECIMAL(12,2) DEFAULT 0;

DECLARE v_allowed DECIMAL(12,2);

DECLARE v_status VARCHAR(10) DEFAULT 'open';

DECLARE v_msg VARCHAR(255);

SELECT IFNULL(AuctionStatus, 'closed') INTO v_status FROM Artwork WHERE ArtworkID = NEW.ArtworkID;

IF v_status = 'closed' THEN

SET v_msg = 'Sorry — auction closed. Better luck next time.';

SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = v_msg;

END IF;

SELECT IFNULL(MAX(BidAmount), 0) INTO v_max FROM Bid WHERE ArtworkID = NEW.ArtworkID;

SELECT IFNULL(MAX(StartPrice), 0) INTO v_start FROM Exhibition_Displays_Artwork WHERE ArtworkID = NEW.ArtworkID;

SET v_allowed = GREATEST(v_max, v_start);

IF NEW.BidAmount <= v_allowed THEN

SET v_msg = CONCAT('Bid amount too low. Minimum must be greater than ', FORMAT(v_allowed, 2));

SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = v_msg;

END IF;

END $$

DELIMITER ;

-- TRIGGER: AFTER INSERT ON Bid (sync status)

DELIMITER $$

CREATE TRIGGER trg_bid_after_insert

AFTER INSERT ON Bid

FOR EACH ROW

BEGIN

DECLARE v_status VARCHAR(10) DEFAULT 'open';

SELECT IFNULL(AuctionStatus, 'closed') INTO v_status

FROM Artwork

WHERE ArtworkID = NEW.ArtworkID;

IF v_status <> 'closed' THEN

IF EXISTS (SELECT 1 FROM Artwork_Auction_Status WHERE ArtworkID = NEW.ArtworkID) THEN

  UPDATE Artwork_Auction_Status

    SET HighestBid = NEW.BidAmount,

        HighestBidderID = NEW.BuyerID,

        LastBidTime = NEW.BidTime

  WHERE ArtworkID = NEW.ArtworkID;

ELSE

  INSERT INTO Artwork_Auction_Status (ArtworkID, HighestBid, HighestBidderID, LastBidTime)

  VALUES (NEW.ArtworkID, NEW.BidAmount, NEW.BuyerID, NEW.BidTime);

END IF;

END IF;

END$$

DELIMITER ;

-- PROCEDURE: close_auction (record winner and set artwork status closed)

DELIMITER $$

CREATE PROCEDURE close_auction(IN pArtworkID INT)

BEGIN

DECLARE v_bid DECIMAL(12,2);

DECLARE v_bidder INT;

DECLARE v_status VARCHAR(10) DEFAULT 'open';

DECLARE v_msg VARCHAR(255);

SELECT IFNULL(AuctionStatus, 'open') INTO v_status FROM Artwork WHERE ArtworkID = pArtworkID;

IF v_status = 'closed' THEN

SET v_msg = 'Auction already closed for this artwork.';

SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = v_msg;

END IF;

START TRANSACTION;

SELECT HighestBid, HighestBidderID INTO v_bid, v_bidder

FROM Artwork_Auction_Status WHERE ArtworkID = pArtworkID FOR UPDATE;

IF v_bid IS NULL OR v_bid = 0 THEN

ROLLBACK;

SET v_msg = 'No bids for this artwork; cannot close auction.';

SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = v_msg;

ELSE

INSERT INTO AuctionWinner (ArtworkID, BuyerID, WinningAmount, ClosedAt)

  VALUES (pArtworkID, v_bidder, v_bid, NOW());



UPDATE Artwork SET AuctionStatus = 'closed' WHERE ArtworkID = pArtworkID;



COMMIT;

END IF;

END $$

DELIMITER ;

-- PROCEDURE: open_auction (re-open an artwork for bidding)

DELIMITER $$

CREATE PROCEDURE open_auction(IN pArtworkID INT)

BEGIN

DECLARE v_status VARCHAR(10) DEFAULT 'open';

DECLARE v_msg VARCHAR(255);

SELECT IFNULL(AuctionStatus, 'open') INTO v_status FROM Artwork WHERE ArtworkID = pArtworkID;

IF v_status = 'open' THEN

SET v_msg = 'Auction is already open for this artwork.';

SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = v_msg;

END IF;

UPDATE Artwork SET AuctionStatus = 'open' WHERE ArtworkID = pArtworkID;

IF NOT EXISTS (SELECT 1 FROM Artwork_Auction_Status WHERE ArtworkID = pArtworkID) THEN

INSERT INTO Artwork_Auction_Status (ArtworkID, HighestBid, HighestBidderID, LastBidTime)

  VALUES (pArtworkID, 0, NULL, NULL);

END IF;

END $$

DELIMITER ;

-- Helpful commented tests (run manually as needed)

-- SELECT get_highest_bid(1) AS highest_for_1;

-- CALL place_bid(2, 2, 22000.00);

-- CALL close_auction(1);

-- CALL open_auction(1);

-- End of script

is this really fine for review 3