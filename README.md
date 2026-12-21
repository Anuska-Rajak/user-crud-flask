# user-crud-flask
# Flask User CRUD API

A REST API built with Python and Flask that performs CRUD operations using local JSON storage (`data.json`).

## Setup & Run
```bash
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Server runs on `http://127.0.0.1:5000`.

## Endpoints
- `POST /users` – Create a new user
- `GET /users` – List all users
- `GET /users/<identifier>` – Get a single user by UUID/id or email
- `PUT /users/<identifier>` – Update user fields by id or email
- `DELETE /users/<identifier>` – Delete a user by id or email
