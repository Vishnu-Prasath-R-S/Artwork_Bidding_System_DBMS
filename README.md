# Artwork Bidding System

A database-centric auction platform demonstrating production-oriented relational design, transactional integrity, and database-level business logic using MySQL. The system enforces auction rules directly within the database layer, with a Streamlit admin interface for management and testing.

> **Academic Project** |  Developed as part of a university coursework and extended independently
> **Status:** Independently maintained and extended

---

## Overview

Traditional auction systems often delegate validation logic to application code, creating opportunities for data inconsistencies. This project takes a **database-first approach**, ensuring auction correctness through constraints, triggers, and stored procedures—making invalid bids impossible to persist, even if application logic fails.

### Key Capabilities
- Complete artwork and exhibition lifecycle management
- Atomic bid placement with automatic validation
- Real-time highest-bid tracking
- Transaction-safe auction closure with winner archival
- Administrative interface for testing and data management

---

## Technology Stack

| Layer | Technology |
|-------|-----------|
| **Database** | MySQL |
| **Business Logic** | SQL (DDL, DML, Triggers, Stored Procedures) |
| **Admin Interface** | Python + Streamlit |
| **Database Driver** | mysql-connector-python |
| **Data Visualization** | Pandas |

---

## Architecture & Features

### Database Design

**Normalized Relational Schema**
- Clean entity relationships with proper normalization
- Many-to-many Exhibition–Artwork mapping via junction table
- Referential integrity enforced through foreign key constraints

**Database-Enforced Business Rules**

- **`place_bid()` Stored Procedure**
  - Validates auction open/closed status
  - Enforces minimum bid increments
  - Atomically updates current highest bid
  
- **`trg_bid_before_insert` Trigger**
  - Defense-in-depth validation layer
  - Blocks invalid bids from direct table inserts
  - Ensures data integrity regardless of entry point

- **`close_auction()` Transaction**
  - Explicit transaction control prevents race conditions
  - Atomic status updates and winner recording
  - Permanent archival to auction history table

- **`get_highest_bid()` Function**
  - Efficient retrieval of current bid state
  - Optimized for frequent queries

### Performance Optimization

- **Denormalized `Artwork_Auction_Status` Table**
  - Eliminates repeated aggregation scans
  - Trigger-synchronized with bid activity
  - Significant performance gain on large datasets

---

## Admin Interface

The Streamlit dashboard provides administrative capabilities:

- **Entity Management:** Full CRUD operations on all tables
- **Procedure Execution:** Direct invocation of stored procedures and functions
- **Query Console:** Execute complex SQL queries (joins, aggregates, nested queries)
- **Live Monitoring:** Real-time visualization of database state

*Note: This interface is designed for testing and administration, not end-user interaction.*

---

## Project Structure

```
Artwork_Bidding_System_DBMS/
│
├── Main.sql                 # Complete schema, sample data, and business logic
├── streamlit_app.py         # Administrative interface
├── dbms_mini_report.pdf     # Design documentation and analysis
└── README.md                # This file
```

---

## Quick Start

### 1. Initialize Database

```sql
SOURCE Main.sql;
```

This script creates:
- Complete database schema
- Sample test data
- All stored procedures, triggers, and functions

### 2. Launch Admin Interface

```bash
pip install streamlit mysql-connector-python pandas
streamlit run streamlit_app.py
```

Configure database connection details when prompted.

---

## Learning Outcomes

This project demonstrates:

✓ **Relational Database Design** – Proper normalization and entity modeling  
✓ **ACID Transactions** – Correct use of transactions and isolation levels  
✓ **Database Business Logic** – Enforcement of rules at the data layer  
✓ **Trigger & Procedure Design** – Practical application of advanced SQL features  
✓ **Backend-First Architecture** – Database as the source of truth

---

## Scope & Limitations

**In Scope:**
- Data integrity and correctness
- Auction lifecycle management
- Database-level validation and enforcement

**Out of Scope:**
- Payment processing integration
- Public-facing UI/UX
- User authentication system
- Email notifications

The focus is deliberately on **database engineering principles** rather than full-stack application development.

---

## Contributing

This is an educational project maintained for learning purposes. Issues and suggestions are welcome.

---

## License

Educational use permitted. Please credit original work if referencing or extending.