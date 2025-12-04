🚀 FinGuard – Financial Anomaly Detection & Monitoring System

A Smart Dashboard to Detect, Analyze, and Manage Suspicious Financial Activity

📌 Overview
FinGuard is a full-stack Flask web application that monitors financial transactions and automatically detects anomalies such as:
unusually high amounts
transactions with new merchants
rare spending categories
abnormal patterns in time-series data
It provides a clean dashboard, interactive charts, exportable reports, and a complete anomaly management panel.
The system also includes user authentication with Flask-Login, CSV upload support, data filtering, and risk-scoring—making it suitable for:

✔ Academic projects
✔ Resume / portfolio showcase
✔ Financial data analysis
✔ Fraud detection demos

🎯 Key Features

🔐 User Authentication
Secure login & registration (Flask-Login)
Password hashing (Werkzeug)
Personalized dashboard after login
Protected routes to prevent unauthorized access

📊 Interactive Dashboard
Includes:
Total transactions
Open anomalies
Resolved anomalies
High-severity alerts
Pie chart: Anomalies by Type
Line chart: Anomalies Over Time
Gauge chart: Overall Risk Score (0–100)

🧠 Automated Anomaly Detection
Based on rule-driven analysis:
High Amount Detection
New Merchant Detection
Rare Category Detection
Each anomaly is scored with severity (HIGH / MEDIUM / LOW).

📁 CSV Upload & Transaction Parsing
Upload bank statements / transaction CSV files
Automatic extraction & storage of transaction data
Immediate anomaly detection after upload

🧾 Anomaly Management Panel
View all anomalies in a structured table
Filter by status (Open / Resolved)
Filter by severity (High / Medium / Low)
Search across all anomaly fields
Resolve anomalies with a single click
Popup modal view for anomaly details
Export anomalies as CSV (filtered results included)

📂 Transactions Page
View full transaction history
Search transactions
Linked with anomalies and users

🏗 Tech Stack
Backend
Python
Flask
Flask-Login
SQLAlchemy ORM
SQLite database
Frontend
HTML / Jinja2
Bootstrap 5
Chart.js (Pie, Line, Gauge visualizations)
Other Tools
Pandas (CSV ingest & processing)
Werkzeug password hashing
Git + GitHub for version control

📦 Project Structure
fin_guard/
│── app.py                  # Main Flask application
│── db.py                   # Database models (User, Transaction, Anomaly)
│── utils.py                # CSV parsing
│── anomaly_service.py      # Rule-based anomaly detection logic
│── requirements.txt        # Dependencies
│── fin_guard.db            # SQLite database (auto-generated)
│
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── anomalies.html
│   ├── transactions.html
│   ├── upload.html
│   ├── login.html
│   └── register.html
│
└── static/                 # (Optional: charts, CSS, images)

🚀 How to Run Locally
1️⃣ Clone the repository
git clone https://github.com/<your-username>/fin_guard.git
cd fin_guard
2️⃣ Create & activate virtual environment
python -m venv venv
venv\Scripts\activate     # Windows
3️⃣ Install dependencies
pip install -r requirements.txt
4️⃣ Run the application
python app.py

Server runs at:

👉 http://127.0.0.1:5000/

📘 Usage Flow
Register & log into the system
Upload a CSV file of financial transactions
FinGuard analyzes and flags anomalies
View results on the dashboard
Filter / search / resolve anomalies
Export reports as CSV

📈 Risk Score Calculation
Risk Score (0–100) is computed using:
Number of open anomalies
Number of high-severity anomalies
Weighted scoring model
Displayed using a semi-circular gauge chart.

🔐 Authentication Logic
Passwords are hashed using Werkzeug
Only logged-in users can access:
Dashboard
Upload
Transactions
Anomalies
Export CSV
Supports session-based authentication

🛠 Future Enhancements (Suggested)
ML-based anomaly detection
Role-based access (Admin / User)
Monthly spending analytics
Advanced fraud scoring model
REST API endpoints
Dark mode UI

🏅 Why This Project Is Valuable
✔ Demonstrates backend engineering
✔ Showcases data processing + analytics
✔ Includes authentication & authorization
✔ Professional dashboard UI
✔ Real-world anomaly detection logic
✔ Perfect for B.Tech final year / internship portfolio

👤 Author
Parshv Kothari
📍 India
💼 B.Tech 4th Year – Tech & Finance Projects
🔗 GitHub: https://github.com/
<parshv00>

⭐ If you like this project, don't forget to star the repo!
