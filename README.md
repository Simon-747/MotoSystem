# MotoSystem

MotoSystem is a motorcycle management and maintenance system developed with **Python and FastAPI**. It allows users to manage users, motorcycles, maintenance records, spare parts, and invoices through a REST API and a web interface.

The application includes a dashboard with general statistics, invoiced revenue, and monthly maintenance charts.

## Features

- **User Management:** Register, consult, update, and delete users, including profile image uploads.
- **Motorcycle Management:** Manage motorcycles associated with registered users.
- **Maintenance Management:** Record and manage motorcycle maintenance history.
- **Spare Parts Management:** Manage spare parts, categories, brands, prices, stock, and motorcycle compatibility.
- **Invoice Management:** Create and manage invoices, including automatic calculations of labor and spare parts.
- **Dashboard:** Display general statistics, total invoiced revenue, and monthly maintenance charts.
- **Image Storage:** Upload and manage user profile images using Supabase Storage.
- **Data Validation:** Apply frontend and backend validations and enforce business rules.
- **Web Interface:** Manage records through HTML forms and a responsive interface.
- **Search:** Search for records directly through the web interface.

## Technologies

- Python 3.13
- FastAPI
- SQLModel
- SQLAlchemy
- PostgreSQL (Neon)
- SQLite (local development, if configured)
- Pydantic
- Jinja2
- HTML and CSS
- Bulma
- Chart.js
- Supabase Storage
- Vercel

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

### 4. Configure environment variables

Configure the environment variables required by the application for database connectivity and Supabase Storage.

For production, MotoSystem uses PostgreSQL hosted on Neon and Supabase Storage for user images.

Do not upload credentials, secret keys, or your `.env` file to GitHub.

## Running the Application

Start the development server with:

```bash
fastapi dev main.py
```

Access the application and API documentation:

- **Web Interface:** http://127.0.0.1:8000/
- **Swagger UI:** http://127.0.0.1:8000/docs

## Database

MotoSystem uses **PostgreSQL hosted on Neon** for production data persistence.

## Deployment

The application is deployed on **Vercel**, with Neon providing the production database and Supabase Storage managing user profile images.

## Repository

[GitHub - MotoSystem](https://github.com/Simon-747/MotoSystem)

## Author

**Simón Raúl Rodríguez Velosa**