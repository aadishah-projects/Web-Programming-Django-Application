# Django ConceptLab Portal

Django ConceptLab Portal is a personalized Django lab project created for **Aditya Kumar Shah (Roll No. 080BCT011)**. It was organized specifically to match the teacher's lab requirement list in one integrated application:

- Handling Requests & Responses
- Form Data Handling & Sessions
- Routing, Middleware, and Templating
- Database Integration: Relational vs NoSQL, CRUD, and ORM
- Authentication & Authorization with Cookies and Sessions
- Middleware for Logging, Error Handling, and Security

## Main Features

- Requirement-mapped dashboard with explicit concept sections
- Preference form that stores values in sessions and cookies
- Faculty-only course CRUD using Django permissions
- Student note CRUD with ownership checks
- JSON status endpoint for request/response demonstration
- Database concepts page for relational vs NoSQL-style storage
- Custom middleware for audit logging, friendly error handling, and response security headers

## Demo Accounts

- Faculty: `faculty` / `faculty123`
- Student: `aditya` / `aditya123`

## Run the Project

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py seed_lab_data
python manage.py runserver
```

Then open `http://127.0.0.1:8000/`.

## Important Routes

- `/` teacher-requirement dashboard
- `/api/status/` JSON response
- `/concepts/database/` relational vs NoSQL explanation
- `/notes/` student note CRUD
- `/cause-error/` middleware error handling demo
- `/admin/` Django admin

## Screenshots

Generated screenshots are stored in `docs/screenshots/`.

## GitHub Submission Note

Repository URL: `https://github.com/aadishah-projects/Web-Programming-Django-Application.git`
