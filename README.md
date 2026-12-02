<div align="center">

# 💊 PharmaCare
### Enterprise Multi-Branch Pharmacy & Inventory Management System

![Python](https://img.shields.io/badge/Python-3.14-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-6.1-092E20?style=for-the-badge&logo=django&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)
![Database](https://img.shields.io/badge/Database-SQLite%20%7C%20PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-success?style=for-the-badge)

**PharmaCare** is a full-stack, production-oriented web application built with **Django (MVT Architecture)** to digitize and streamline daily retail and multi-branch pharmacy operations. It eliminates manual ledger errors through real-time POS billing, automated stock and due recalculations on sales returns, inter-branch inventory transfers, and granular role-based access control.

</div>

---

## Table of Contents
- [Key Features](#key-features)
- [Technology Stack](#technology-stack)
- [Project Architecture](#project-architecture)
- [Installation and Local Setup](#installation-and-local-setup)
- [Screenshots](#screenshots)
- [License](#license)

---

## Key Features

### 1. Point of Sale (POS) & Automated Returns
- **Instant Autocomplete Lookup:** Search medicines rapidly by brand name, generic composition, or pharmaceutical manufacturer.
- **Dynamic Billing Engine:** Supports item-level quantity adjustments, custom discounts, partial payments, due tracking, and print-ready customer invoices.
- **Transactional Sales Returns:** Processing a return atomically restores inventory stock levels and recalculates customer `paid_amount` and `due_amount`.

### 2. Multi-Branch Inventory & Stock Control
- **Proactive Stock Alerts:** Real-time visual indicators for low-stock and out-of-stock medications.
- **Expiry Date Monitoring:** Tracks batch expiration dates to prevent the dispensing of expired drugs.
- **Inter-Branch Stock Transfers:** Seamlessly transfer inventory between branches with complete audit trails.
- **One-Click CSV Export:** Download complete branch inventory datasets for external auditing and reporting.

### 3. 4-Tier Role-Based Access Control (RBAC)

| Role | Access Scope & Core Responsibilities |
| :--- | :--- |
| **Admin** | Unrestricted system control, branch creation, staff onboarding, role assignments, and global financial reports. |
| **Manager** | Branch-level oversight, staff supervision, inter-branch stock transfers, and sales performance analytics. |
| **Pharmacist** | Inventory CRUD operations, generic drug lookup, expiry management, and POS billing. |
| **Salesman** | Dedicated POS counter operations, invoice printing, customer due collection, and sales return processing. |

### 4. Salesman Performance & Financial Analytics
- Filter transactions dynamically by **Salesman** and custom **Date Ranges**.
- Track key KPIs (**Total Invoices, Gross Sales, Collected Amount, Outstanding Dues**) paired with an itemized breakdown of medicines sold per staff member.

---

## Technology Stack

| Layer | Technologies Used |
| :--- | :--- |
| **Backend** | Python 3.14, Django 6.1 (MVT Pattern, Django ORM) |
| **Frontend** | HTML5, CSS3, Bootstrap 5.3, Bootstrap Icons, Vanilla JavaScript (ES6+) |
| **Database** | SQLite3 (Development), PostgreSQL (Production-ready) |
| **Tools & Utilities** | Git, GitHub, CSV Data Export |

---

## Project Architecture

```text
config/
├── accounts/        # Custom User Profile, Multi-Branch Setup, Auth & 4-Tier RBAC
├── inventory/       # Medicine CRUD, Live Search, Expiry Alerts, Stock Transfer, CSV Export
├── sales/           # POS Billing Engine, Printable Invoices, Sales Returns, Staff Reports
├── suppliers/       # Pharmaceutical Manufacturers & Supplier Directory
├── customers/       # Customer Profiles, Purchase History & Due Ledger
├── templates/       # Modular, Responsive Bootstrap 5 UI Templates
├── manage.py        # Django CLI Management Utility
└── requirements.txt # Project Dependencies


```
---

## Installation and Local Setup

Follow these steps to run **PharmaCare** locally on your machine:

1. **Clone the Repository & Enter Project Folder:**
   `git clone [https://github.com/robinahamed032-hub/Pharmacy.git](https://github.com/robinahamed032-hub/Pharmacy.git)`
   `cd Pharmacy/config`

2. **Create & Activate a Virtual Environment:**
   `python -m venv venv`
   - On Windows: `venv\Scripts\activate`
   - On macOS/Linux: `source venv/bin/activate`

3. **Install Required Dependencies:**
   `pip install -r requirements.txt`

4. **Configure Database & Run Migrations:**
   `python manage.py makemigrations`
   `python manage.py migrate`

5. **Create an Administrative User (Superuser):**
   `python manage.py createsuperuser`

6. **Start the Development Server:**
   `python manage.py runserver`
   Open your browser and visit: **`[http://127.0.0.1:8000/accounts/login/](http://127.0.0.1:8000/accounts/login/)`**

---

## Screenshots



| Dashboard & KPI Overview | POS Billing & Invoice |
| :---: | :---: |
| ![Dashboard](screenshots/Screenshot_9.png) | ![POS Billing](screenshots/Screenshot_10.png) |

| Multi-Branch Inventory | Salesman Performance Report |
| :---: | :---: |
| ![Inventory](screenshots/Screenshot_11.png) | ![Reports](screenshots/Screenshot_12.png) |

---

## License

This project is developed for academic, research, and portfolio demonstration purposes. Feel free to fork and adapt it for learning.
