# Expense Splitter v2

![CI](https://github.com/ShreyBanala/expense-splitter-v2/actions/workflows/ci.yml/badge.svg)

A web app for tracking shared expenses. Create a group, add its members, log expenses, and split each expense among the members of that group. The app shows each member's balance and the fewest payments needed to settle all debts.

## Tech stack
- Python, Django, Django REST Framework
- PostgreSQL
- Docker and docker-compose
- GitHub Actions (CI)
- Planned: deployment on AWS EC2

## Features
- [x] Groups, members, and expenses stored in PostgreSQL
- [x] Django admin for adding and editing data
- [x] Validation: unique group names, amounts of at least $0.01, payer and split members must belong to the expense's group, expenses can't be deleted by removing their payer
- [x] REST API endpoints for groups, members, and expenses
- [x] Balances: each member's balance in a group
- [x] Settle-up: the fewest payments to clear all debts in a group
- [x] 10 automated tests, run on every push with GitHub Actions
- [x] Docker setup for the app and PostgreSQL
- [ ] Deployment on AWS EC2

## API endpoints
- `/api/groups/`, `/api/members/`, `/api/expenses/`
- `/api/groups/<id>/balances/`: each member's balance
- `/api/groups/<id>/settle_up/`: the fewest payments to settle all debts

Example settle-up response:
```json
[
  {"from": "Priya", "to": "James", "amount": "40.00"},
  {"from": "Sam", "to": "James", "amount": "40.00"}
]
```

## Run with Docker
```bash
docker compose up --build
```
Then open http://127.0.0.1:8000/api/

## Run it locally (without Docker)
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
   pip install -r requirements.txt
   ```
3. Create the database tables and start the server:
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```
   Then open http://127.0.0.1:8000/api/ (or http://127.0.0.1:8000/admin).

Database settings are read from environment variables (`DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`), with local defaults.

## Run the tests
With Docker:
```bash
docker compose run --rm web python manage.py test expenses
```
Or locally:
```bash
python manage.py test expenses
```

GitHub Actions runs all 10 tests against PostgreSQL and builds the Docker image on every push to `main`.

## Status
Models, validation, REST API, balances, settle-up, tests, Docker, and CI are done. AWS deployment is next.
