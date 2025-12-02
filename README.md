
# Scott E-Commerce (Full)
A full-featured starter e-commerce app for Scott Francis Njora.

Features:
- Flask backend with SQLAlchemy
- User auth (Flask-Login)
- Admin & Customer dashboards
- Product catalog (CRUD via admin)
- Session cart for customers
- Seed script to populate sample products (robots & laptops)
- Docker + Render-ready setup

## Quick local run (SQLite)
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export FLASK_APP=app.py
export FLASK_ENV=development
flask run --host=0.0.0.0 --port=10000
```

## With Docker (local)
```bash
docker compose up --build
```

## Deploy to Render (Docker)
- Push repo to GitHub
- Create a new Web Service on Render, choose Docker
- Set environment variables (SECRET_KEY, DATABASE_URL if using postgres)
- Deploy
