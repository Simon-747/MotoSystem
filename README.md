# MotoSystem

MotoSystem is a web-based motorcycle workshop management system developed with **Python and FastAPI**. It provides an integrated platform to manage users, motorcycles, maintenance records, spare parts, and invoices through a REST API and a responsive web interface.

The application also includes an interactive dashboard with general statistics, invoiced revenue, and monthly maintenance charts.

## Live Application

**Access MotoSystem here:**

[https://moto-system-byj2grukb-micro297s-projects.vercel.app/](https://moto-system-byj2grukb-micro297s-projects.vercel.app/)

## Features

- **User Management:** Register, consult, update, and delete users, including profile image uploads.
- **Motorcycle Management:** Manage motorcycles associated with registered users.
- **Maintenance Management:** Record and manage motorcycle maintenance history.
- **Spare Parts Management:** Manage spare parts, categories, brands, prices, stock, and motorcycle compatibility.
- **Invoice Management:** Create and manage invoices, including automatic calculations of labor costs and spare parts.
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
- SQLite (local development)
- Pydantic
- Jinja2
- HTML5 and CSS3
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

For production, MotoSystem uses PostgreSQL hosted on Neon and Supabase Storage for user profile images.

Do not upload credentials, secret keys, or your `.env` file to GitHub.

## Running the Application

Start the development server with:

```bash
fastapi dev main.py
```

Access the application and API documentation locally:

- **Web Interface:** http://127.0.0.1:8000/
- **Swagger UI:** http://127.0.0.1:8000/docs

## Database

MotoSystem uses **PostgreSQL hosted on Neon** for production data persistence.

SQLite is also supported for local development, depending on the configured environment.

The database manages the following main entities:

- Users
- Motorcycles
- Maintenances
- Spare Parts
- Bills
- Bill Parts

## Deployment

The application is deployed on **Vercel**.

The production infrastructure uses:

- **Vercel:** Application deployment and hosting.
- **Neon:** PostgreSQL database hosting.
- **Supabase Storage:** User profile image storage.

## Project Documentation

The `docs/` directory contains the technical documentation and supporting materials for the project:

- **Technical Report:** Detailed explanation of the system, its development, architecture, technologies, and functionality.
- **Diagrams:** System activity, class, data model, deployment, and API endpoint diagrams.
- **Evidence:** Screenshots documenting the application's functionality and public deployment.
- **Presentation Form:** Project information submitted for academic evaluation.

## Repository

[GitHub - MotoSystem](https://github.com/Simon-747/MotoSystem)

## Author

**Simón Raúl Rodríguez Velosa**