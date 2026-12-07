# Expense Splitter v2

A web app for tracking shared expenses. Create a group, add its members, log expenses, and split each expense among the members of that group.

## Tech stack
- Python, Django
- PostgreSQL
- Planned: REST API (Django REST Framework), deployment on AWS EC2

## Features
- [x] Groups, members, and expenses stored in PostgreSQL
- [x] Django admin for adding and editing data
- [x] Validation: unique group names, amounts of at least $0.01, payer must belong to the expense's group, expenses can't be deleted by removing their payer
- [ ] REST API endpoints
- [ ] Deployment on AWS EC2

## Run it locally
1. Install PostgreSQL and create the database:
   ```bash
   brew install postgresql@16
   brew services start postgresql@16
   createdb expense_splitter
   ```
2. Create and activate a virtual environment, then install dependencies:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install django djangorestframework "psycopg[binary]"
   ```
3. Create the database tables and start the server:
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```
   Then open http://127.0.0.1:8000/admin.

## Status
Models, admin, and validation are done. REST API is in progress.
