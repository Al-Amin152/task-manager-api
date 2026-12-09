
# Task Manager API

A RESTful Task Manager API built with Python, FastAPI, and SQLite.

This project allows users to create, retrieve, update, delete, filter, and organize tasks through HTTP endpoints.

## Features

- Create new tasks
- Retrieve all tasks or a specific task
- Update existing tasks
- Delete tasks
- Filter tasks by status and priority
- Pagination support
- Task statistics
- Input validation
- Duplicate task prevention
- SQLite database storage
- Automated testing with pytest

## Technologies Used

- Python
- FastAPI
- SQLite
- Pydantic
- Uvicorn
- Pytest
- HTTPX

## Project Structure

    task-api/
    ├── tests/
    │   └── test_main.py
    ├── .gitignore
    ├── main.py
    ├── requirements.txt
    └── README.md

## Installation and Setup

### 1. Clone the repository

    git clone https://github.com/Al-Amin152/task-manager-api.git

### 2. Navigate to the project folder

    cd task-manager-api

### 3. Create a virtual environment

    python -m venv venv

### 4. Activate the virtual environment

Windows PowerShell:

    .\venv\Scripts\Activate.ps1

### 5. Install dependencies

    pip install -r requirements.txt

### 6. Run the API

    python -m uvicorn main:app --reload

The API will be available at:

    http://127.0.0.1:8000

## API Documentation

Interactive API documentation:

    http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Check API health |
| POST | /tasks | Create a task |
| GET | /tasks | Retrieve tasks |
| GET | /tasks/{task_id} | Retrieve a task by ID |
| PUT | /tasks/{task_id} | Update a task |
| DELETE | /tasks/{task_id} | Delete a task |
| GET | /tasks/stats | Get task statistics |

### Filtering and Pagination

Examples:

    GET /tasks?status=todo

    GET /tasks?priority=high

    GET /tasks?page=1&limit=10

## Running Tests

Run the automated test suite:

    python -m pytest -v

## Database

The project uses SQLite to store task information.

The database is automatically initialized when the application starts.

## AI Assistance

AI coding assistance was used during development for learning, code guidance, debugging, and testing. The implementation was reviewed and tested by the developer.

## Author

Al-Amin
