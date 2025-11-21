# Hospital-Management-System (DBMS Mini Project)

A Flask + MySQL-based Hospital Management System demonstrating CRUD operations, triggers, functions, procedures, and a full web frontend with HTML/CSS.

---

# Overview

The Hospital Management System is a database-backed web application designed to manage hospital operations such as patient records, doctor details, appointments, and billing.

The project integrates Flask (Python) with a MySQL database, implementing advanced DBMS concepts like stored procedures, triggers, functions, joins, and complex queries. It provides a clean and simple UI for interacting with the hospital database.

---

# Key Features & SQL Concepts

## Patient Management

* Add, update, view, and delete patients
* Demonstrates: CRUD (INSERT, SELECT, UPDATE, DELETE)

## Doctor Management

* Add/view doctors by specialization and availability
* Demonstrates: Filter + ORDER BY queries

## Appointment Booking

* Book appointments between patients and doctors
* Demonstrates: JOIN Queries

## Billing System

* Generates a bill for a patient using services such as consultation, tests, etc.
* Demonstrates: Stored Procedure – GenerateBill()

## Billing Trigger Log

* Trigger automatically logs billing activity
* Demonstrates: Trigger – after_billing_insert

## Total Bill Amount Function

* Calculates the total bill for a patient
* Demonstrates: SQL Function – GetTotalBillAmount()

## Pending Appointments

* Lists all patients with appointments that are yet to be completed
* Demonstrates: Nested Queries

## Doctor–Patient Service Summary

* Displays assigned doctor and patient details
* Demonstrates: JOIN Queries and Aggregate Queries (GROUP BY)

---

# Advanced SQL Components Used

## Trigger: after_billing_insert

Automatically updates billing logs after a new bill is inserted.

## Stored Procedure: GenerateBill()

Generates a structured bill and inserts data into the billing table.

## Function: GetTotalBillAmount()

Returns the total amount spent by a patient.

---

# Database Schema

## patient

(PatientID, Name, Age, Gender, Address, Phone)

## doctor

(DoctorID, Name, Specialization, Phone)

## appointment

(AppointmentID, PatientID, DoctorID, Date, Status)

## billing

(BillID, PatientID, Amount, Date, Status)

## billing_log

(LogID, BillID, Date, Description)

---

# Normalization

All tables are normalized to Third Normal Form (3NF), ensuring minimal redundancy and maintaining data integrity.

---

# How to Run the Application

## Step 1: Import Database

Use MySQL Workbench or CLI to import database files.

```
SOURCE database/schema.sql;
SOURCE database/triggers.sql;
SOURCE database/procedures.sql;
```

## Step 2: Install Dependencies

```
pip install -r requirements.txt
```

## Step 3: Run the Application

```
python app.py
```

---

# Conclusion

This project successfully demonstrates a complete end-to-end Database Management System integrated with a Flask frontend. It covers all major DBMS components including DDL, DML, CRUD operations, stored procedures, functions, triggers, joins, complex queries, and normalization (3NF).
