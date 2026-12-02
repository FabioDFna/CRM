# CRM

A small customer relationship system for one company. It keeps the path from a first contact to the work assigned to an employee.

A contact can become a client. A client has projects. A project has offers. When an offer is accepted, one activity is created and can be assigned to an employee. Removing a record does not delete the row: it is marked as removed and hidden from the lists.

Three kinds of account are supported:

- **Superadmin**: the developer. Full access, including the technical admin area.
- **Admin**: the company owner. Can add, change, and remove clients, projects, offers, and activities, without the developer-only tools.
- **Employee**: sees only the activities assigned to them and can update those. Cannot delete records or create projects, clients, or offers.

The application is a Django project. Data is stored in a local SQLite file, `db.sqlite3`. The CRM interface is available at `http://127.0.0.1:8000/` and requires a Django account. Admin and employee access is managed through the Django groups `CRM Admin` and `CRM Dipendente`; superusers retain full access. Employees see and update only activities assigned to their linked account. The Django admin remains available at `http://127.0.0.1:8000/admin/`.

Create the first account once with:

```powershell
.\.venv\Scripts\python.exe manage.py createsuperuser
```

From the project folder, start the development server with:

```powershell
.\.venv\Scripts\python.exe manage.py runserver
```

