# 📌 Placement Portal Web Application

## 📖 Overview

This is a **Placement Portal Web Application** built using **Flask, SQLite, and SQLAlchemy**.
It allows **students, companies, and admin** to interact in a placement system.

---

## 🚀 Features

### 👨‍🎓 Student

* Register and login
* Update profile (education, skills, resume)
* View approved placement drives
* Apply for jobs
* Track application status

---

### 🏢 Company

* Register and login (after admin approval)
* Create and manage placement drives
* View student applications
* Shortlist / Select / Reject students

---

### 🛠 Admin

* Dashboard with total students, companies, drives, applications
* Approve/Reject companies
* Approve/Reject placement drives
* View all applications
* Blacklist students or companies

---

## 🛠 Tech Stack

* Backend: Flask (Python)
* Database: SQLite + SQLAlchemy
* Frontend: HTML, CSS, Bootstrap, Jinja2

---

## ⚙️ Setup Instructions (Windows)

### 1️⃣ Clone or Download Project

Download the project folder and open it in VS Code or terminal.

---

### 2️⃣ (Optional but Recommended) Create Virtual Environment

```
python -m venv venv
venv\Scripts\activate
```

---

### 3️⃣ Install Dependencies

```
pip install -r requirements.txt
```

---

### 4️⃣ Run the Application

```
python app.py
```

---

### 5️⃣ Open in Browser

Go to:

```
http://127.0.0.1:5000/
```

---

## 🗄 Database

* SQLite database is used
* Automatically created when app runs

---

## 📁 Project Structure

```
placement-portal-app/
│
├── app.py
├── models.py
├── requirements.txt
├── README.md
│
├── templates/
├── static/
│   └── resumes/
```

---


## 🎯 Future Improvements

* Email notifications
* Better UI/UX

---

## 👨‍💻 Author

Dilshaz Hussain

---
