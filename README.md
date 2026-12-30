
# SmartTask AI 🚀

A project management backend API built with Django REST Framework and PostgreSQL.

SmartTask AI helps users manage their projects and tasks through a secure RESTful API with authentication, permissions, search, filtering, and pagination.

## 🚀 Features

- User authentication and authorization.
- Create, read, update, and delete projects.
- Create, read, update, and delete tasks.
- Assign tasks to users.
- Link tasks to projects.
- User-based data isolation.
- Search tasks by title and description.
- Filter tasks by status.
- Pagination with configurable page size.
- Project ownership validation.
- Automated API tests.
- PostgreSQL database integration.
- Environment variable configuration using `.env`.

## 🛠️ Technologies Used

- Python 3.12
- Django 6.1
- Django REST Framework 3.18
- PostgreSQL 17
- psycopg
- python-dotenv
- Git & GitHub

## 📂 Project Structure

```text
SmartTask-AI/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── tasks/
│   ├── migrations/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   └── tests.py
│
├── .env
├── .gitignore
├── manage.py
└── README.md
```

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/nadarustem-byte/SmartTask-AI.git
cd SmartTask-AI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install django djangorestframework "psycopg[binary]" python-dotenv
```

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
DB_NAME=smarttask_db
DB_USER=postgres
DB_PASSWORD=your_database_password
DB_HOST=localhost
DB_PORT=5432
DJANGO_SECRET_KEY=your_django_secret_key
DJANGO_DEBUG=True
```

Never commit your `.env` file or expose your credentials.

### 6. Run database migrations

```bash
python manage.py migrate
```

### 7. Create a superuser

```bash
python manage.py createsuperuser
```

### 8. Start the development server

```bash
python manage.py runserver
```

Open:

http://127.0.0.1:8000/

## 🔗 API Endpoints

### Tasks

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/tasks/` | List user's tasks |
| POST | `/api/tasks/` | Create a task |
| GET | `/api/tasks/<id>/` | Retrieve a task |
| PUT | `/api/tasks/<id>/` | Update a task |
| PATCH | `/api/tasks/<id>/` | Partially update a task |
| DELETE | `/api/tasks/<id>/` | Delete a task |

### Projects

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/projects/` | List user's projects |
| POST | `/api/projects/` | Create a project |
| GET | `/api/projects/<id>/` | Retrieve a project |
| PUT | `/api/projects/<id>/` | Update a project |
| PATCH | `/api/projects/<id>/` | Partially update a project |
| DELETE | `/api/projects/<id>/` | Delete a project |

## 🔍 Search, Filtering & Pagination

Search tasks:

```http
GET /api/tasks/?search=Design
```

Filter by status:

```http
GET /api/tasks/?status=pending
```

Combine search and filtering:

```http
GET /api/tasks/?search=Design&status=pending
```

Pagination:

```http
GET /api/tasks/?page=1&page_size=5
```

## 🧪 Testing

Run automated tests:

```bash
python manage.py test
```

The project currently includes 8 automated tests covering authentication, user data isolation, project ownership validation, search, filtering, and pagination.

## 🔐 Security

- Authenticated access to API endpoints.
- User-specific task and project access.
- Project ownership validation.
- Sensitive configuration stored in environment variables.
- `.env` excluded from Git tracking.

## 👩‍💻 Author

**Nada Rustem**

GitHub: https://github.com/nadarustem-byte

LinkedIn: https://www.linkedin.com/in/nada-rustem-897090447/

---

Built as a backend engineering portfolio project.
