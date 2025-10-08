Your CSV file needs to be a simple text file containing comma-separated values with six specific columns. Each row should represent a single data reading from your ORC test setup at a particular moment.

## Required CSV Format
The file must contain the following headers exactly as written (lowercase, with underscores).

Column Header	Description	Required Unit	Example Value
timestamp	The date and time of the measurement.	YYYY-MM-DD HH:MM:SS	2025-10-08 09:30:00
T_evaporator	The working fluid temperature at the evaporator exit.	Degrees Celsius (°C)	95.5
T_condenser	The working fluid temperature in the condenser.	Degrees Celsius (°C)	35.2
P_evaporator	The working fluid pressure in the evaporator.	Kilopascals (kPa)	1250.5
P_condenser	The working fluid pressure in the condenser.	Kilopascals (kPa)	350.1
mass_flow_rate	The mass flow rate of the working fluid.	Kilograms/sec (kg/s)	0.15



csv file:

Column Header	Description	Required Unit	Example Value	
timestamp	The date and time of the measurement.	YYYY-MM-DD HH:MM:SS	2025-10-08 9:30:00	
T_evaporator	The working fluid temperature at the evaporator exit.	Degrees Celsius (°C)	95.5	
T_condenser	The working fluid temperature in the condenser.	Degrees Celsius (°C)	35.2	
P_evaporator	The working fluid pressure in the evaporator.	Kilopascals (kPa)	1250.5	
P_condenser	The working fluid pressure in the condenser.	Kilopascals (kPa)	350.1	
mass_flow_rate	The mass flow rate of the working fluid.	Kilograms/sec (kg/s)	0.15	
















# ORC Performance Analyzer & Optimizer

![Python Version](https://img.shields.io/badge/python-3.10+-blue.svg)
![Django Version](https://img.shields.io/badge/django-4.2-green.svg)
![License](https://img.shields.io/badge/license-MIT-lightgrey.svg)

A web-based platform built with Python and Django to automate the thermodynamic analysis and performance optimization of Organic Rankine Cycle (ORC) systems. This project, developed in collaboration with the Mechanical Energy Department at IIT BHU, allows researchers to upload raw experimental data, visualize key performance metrics, and use machine learning to predict optimal operating conditions through an interactive dashboard.



## 🚀 Key Features

* **Dynamic Data Upload:** Accepts CSV files directly from an ORC test setup.
* **Thermodynamic Analysis:** Instantly calculates critical metrics like **Thermal Efficiency**, **Net Work Output**, and **Carnot Efficiency** using the high-accuracy **CoolProp** library.
* **Interactive Visualization:** Generates dynamic **T-s diagrams** and comparison plots (e.g., Efficiency vs. Pressure) using **Plotly.js**, allowing for the visual comparison of multiple experimental runs.
* **ML-Powered Optimization:** Trains a machine learning model on the fly to predict performance and uses **SciPy** to recommend optimal operating conditions for maximizing efficiency.
* **Comprehensive Reporting:** Exports analysis summaries and plots into professional **PDF and Excel** reports.

## 💻 Technology Stack

* **Backend:** Python, Django, Django REST Framework
* **Frontend:** HTML, CSS, JavaScript
* **Data Science & Analysis:** Pandas, NumPy, Scikit-learn, SciPy
* **Thermodynamics:** CoolProp
* **Visualization:** Plotly.js
* **Reporting:** ReportLab, openpyxl
* **Database:** SQLite (development), PostgreSQL (production-ready)

## 🛠️ Setup and Installation

Follow these steps to run the project locally.

1.  **Clone the repository:**
    ```bash
    git clone <your-repository-url>
    cd orc_project
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    # For Windows
    python -m venv venv
    venv\Scripts\activate

    # For macOS/Linux
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run Django migrations:**
    ```bash
    python manage.py makemigrations
    python manage.py migrate
    ```

5.  **Start the development server:**
    ```bash
    python manage.py runserver
    ```
    The application will be available at `http://127.0.0.1:8000/`.

## 📄 How to Use

1.  Navigate to the homepage at `http://127.0.0.1:8000/`.
2.  Enter a **Run Name** and confirm the **Working Fluid**.
3.  Upload a valid CSV file with your experimental data.
4.  Click **Analyze**.
5.  View the summary cards, optimization results, and interactive plots.
6.  Upload another run to compare results on the same plots.
7.  Select plots using the checkboxes and click **"Download PDF with Plots"** to generate a full report.

### **Required CSV File Format**

Your CSV file **must** contain the following headers with data in the specified units.

| Column Header      | Description                  | Required Unit           | Example Value         |
| ------------------ | ---------------------------- | ----------------------- | --------------------- |
| `timestamp`        | Date and time of measurement | `YYYY-MM-DD HH:MM:SS`   | `2025-10-08 09:30:00` |
| `T_evaporator`     | Evaporator exit temperature  | Degrees Celsius (**°C**) | `95.5`                |
| `T_condenser`      | Condenser temperature        | Degrees Celsius (**°C**) | `35.2`                |
| `P_evaporator`     | Evaporator pressure          | Kilopascals (**kPa**)   | `1250.5`              |
| `P_condenser`      | Condenser pressure           | Kilopascals (**kPa**)   | `350.1`               |
| `mass_flow_rate`   | Working fluid mass flow rate | Kilograms/sec (**kg/s**) | `0.15`                |

## 🔮 Future Work

-   **User Authentication:** Implement user accounts to save and manage historical analysis runs.
-   **Asynchronous Tasks:** Integrate Celery and Redis to handle large file analyses in the background.
-   **Real-Time Monitoring:** Add support for live data streaming from sensors using MQTT and WebSockets.
-   **Dockerization:** Package the application with Docker for easy and reliable deployment.

## 📄 License

This project is licensed under the MIT License. See the `LICENSE` file for details.