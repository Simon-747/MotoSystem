# MotoSystem 🏍

MotoSystem is a motorcycle management and maintenance system developed with Python and FastAPI. It allows users to manage users, motorcycles, maintenance records, spare parts, and invoices through a REST API and a web interface.

The project uses SQLite for data persistence and Jinja2 and Bulma to provide a user-friendly web interface.

## Features

- **User Management:** Register, consult, update, and delete users, including profile images.
- **Motorcycle Management:** Manage motorcycles associated with users.
- **Maintenance Management:** Record and manage maintenance history.
- **Spare Parts Management:** Manage spare parts, stock, prices, and compatibility.
- **Invoice Management:** Create and manage invoices, including automatic calculations.
- **Data Validation:** Enforce validation rules and prevent invalid operations.

## Technologies

- Python 3.13
- FastAPI
- SQLModel
- SQLAlchemy
- SQLite
- Pydantic
- Jinja2
- Bulma
- HTML and CSS

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Simon-747/MotoSystem.git
cd MotoSystem
```

### 2. Create and activate a virtual environment

**Windows:**

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Running the Application

```bash
fastapi dev main.py
```

Access the application and API documentation:

- **Web Interface:** http://127.0.0.1:8000/
- **Swagger UI:** http://127.0.0.1:8000/docs

## Repository

[GitHub - MotoSystem](https://github.com/Simon-747/MotoSystem)

## Author

**Simón Raúl Rodríguez Velosa**
