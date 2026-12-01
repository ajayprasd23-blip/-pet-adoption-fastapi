# Pet Adoption FastAPI

A REST API application for managing pet adoption, built using **FastAPI, Python, MySQL, and SQLAlchemy ORM**.

## Features

- Create, view, update, and delete pets
- Search pets by name and breed
- Filter pets by species and adoption status
- User registration and login
- Password hashing
- JWT authentication
- Protected user profile endpoint
- MySQL database integration
- SQLAlchemy ORM

## Technologies Used

- Python
- FastAPI
- MySQL
- SQLAlchemy
- Pydantic
- JWT Authentication
- Git and GitHub
- Postman

## Installation

1. Clone the repository:

```bash
git clone https://github.com/ajayprasd23-blip/-pet-adoption-fastapi.git
```

2. Open the project folder:

```bash
cd -pet-adoption-fastapi
```

3. Create and activate a virtual environment:

```bash
py -m venv venv
```

4. Install dependencies:

```bash
py -m pip install -r requirements.txt
```

5. Configure your `.env` file with your MySQL database URL and JWT secret key.

6. Run the application:

```bash
py -m uvicorn main:app --reload
```

## API Documentation

After running the application, visit:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Author

Ajay Prasad S.

GitHub: https://github.com/ajayprasd23-blip