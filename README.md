# 💊 Charity Pharmacy Management System (v1.1)

A Windows desktop application designed to help charity pharmacies manage medicine donations, inventory, patients, and dispensing workflows.

The project started as an Excel-based solution and evolved into a complete desktop application with database integration, smart assistance features, and transaction safety.

---

## 📌 Project Overview

Charity pharmacies deal with a large number of donated medicines, different expiry dates, and continuous dispensing operations.

Managing this manually can make it difficult to:

- Track available medicines
- Monitor stock and expiry dates
- Review patient dispensing history
- Find suitable medicine alternatives
- Protect data from mistakes

This system provides a complete digital workflow to make pharmacy operations faster, safer, and more organized.

---

## 📸 Screenshots

> Application screenshots:

```
screenshots/
```

(Add dashboard, search, dispensing, and reports screenshots)

---

# ✨ Main Features

## 🔍 Advanced Medicine Search

- Integrated database containing **25,000+ medicine records**
- Search using:
  - Commercial / Trade name
  - Active ingredient
  - Manufacturer

---

## 📦 Donation & Inventory Management

- Add donated medicines
- Track:
  - Quantity
  - Batch information
  - Expiry dates
  - Shelf locations
- Monitor available stock

---

## 💊 Dispensing Management

- Register patients
- Record medicine dispensing operations
- Automatic stock updates
- Prevent dispensing more than available quantity
- Full patient medication history

---

## 🔄 Alternative Medicine Suggestions

Suggests available alternatives based on the same active ingredient.

Useful when:
- A medicine is unavailable
- Stock quantity is low

---

## 👥 Chronic Patient Support

- Detects repeated monthly medications
- Helps track patients requiring regular refills

---

## 📊 Dashboard & Reports

- Daily activity summary
- Inventory statistics
- Low stock monitoring
- Medicine status charts
- Excel reports export

---

## 🛡️ Safety & Data Protection

Implemented:

- Database backup system
- Restore functionality
- Automatic backups
- Transaction audit trail
- Safe reversal instead of deleting records
- Error logging system

---

# 🛠️ Technologies Used

- **Python**
- **PyQt6** - Desktop GUI
- **SQLite** - Local database
- **OpenPyXL** - Excel reporting
- **PyInstaller** - Windows packaging

---

# 🧪 Testing & Validation

The system was tested through:

✔ Unit Testing  
✔ Database Operation Testing  
✔ User Workflow Testing  
✔ Final Acceptance Testing

Final acceptance result:

```
9 / 9 Test Scenarios Passed
```

Tested workflows:

- First startup
- Medicine searching
- Donation process
- Dispensing workflow
- Alternative suggestions
- Patient records
- Backup & restore
- Data persistence

---

# 📂 Project Structure

```
Charity Pharmacy System

├── main.py
├── screens.py
├── services.py
├── database.py
├── models.py
├── excel_exporter.py
├── logger.py
├── tests
└── README.md
```

---

# 🚀 Project Journey

This project started as a simple Excel file to organize pharmacy data.

After identifying more workflow challenges, it was redesigned and rebuilt into a complete desktop application.

The goal was not only creating software, but using technology to solve a real healthcare management problem.

---

# 👨‍💻 Developer

Developed by:

**Mohamed Zaghloul**

Pharmacy Student  
Interested in Data Analysis & Healthcare Technology

---

# 📌 Note

This repository is shared as a portfolio project demonstrating the system design, workflow, and implementation.

Executable releases are not publicly distributed.