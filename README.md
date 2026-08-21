# Waste Management System (Python + Tkinter + Oracle ORCL)

A desktop GUI application for managing waste collection and disposal,
built with **Tkinter** and connected to an **Oracle Database (ORCL)**
using the modern **python-oracledb** driver (thin mode — no Oracle
Instant Client installation required).

## Features
- Login screen (against `app_users` table)
- Dashboard with live stats (total records, kg collected, disposed count, active vehicles, breakdown by category)
- Collection Records — add, mark as disposed, delete
- Disposal Records — log disposal method/site for a collected record
- Waste Types — full CRUD
- Vehicles — full CRUD

## Project Structure
```
waste_management_system/
├── schema.sql       # Oracle DDL + seed data — run this first
├── db_config.py      # Oracle connection settings (EDIT THIS)
├── dao.py             # All SQL / data access logic
├── main.py            # Tkinter GUI application (entry point)
├── requirements.txt
└── README.md
```

## 1. Set up the Oracle Database

1. Make sure you have an Oracle DB running and reachable (e.g. Oracle XE,
   Oracle 19c/21c, or a cloud instance) with a service name of `ORCL`
   (or edit the config to match your service name / SID).
2. Connect with SQL*Plus, SQL Developer, or any client as the schema
   owner you want to use (e.g. `system`), and run:
   ```sql
   @schema.sql
   ```
   This creates the tables (`app_users`, `waste_types`, `vehicles`,
   `collection_records`, `disposal_records`) and inserts demo data,
   including a default login:
   - **username:** `admin`
   - **password:** `admin123`

## 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

(`python-oracledb` is pure Python in thin mode — no separate Oracle
Client install needed for a standard connection.)

## 3. Configure the connection

Edit `db_config.py`:

```python
DB_USER = "system"
DB_PASSWORD = "your_password"
DB_HOST = "localhost"
DB_PORT = 1521
DB_SERVICE_NAME = "ORCL"
```

If your database uses a SID instead of a service name, swap the `DSN`
line inside `db_config.py` for the `sid=` version (see comments in
the file).

You can sanity-check connectivity independently with:
```bash
python db_config.py
```
It should print something like `Connected to ORCL`.

## 4. Run the application

```bash
python main.py
```

Log in with `admin` / `admin123` (or `staff1` / `staff123`), then use
the tabs to manage waste types, vehicles, and collection/disposal
records.

## Notes
- Passwords are stored in plain text in the demo schema for
  simplicity — for real deployments, hash passwords (e.g. bcrypt)
  and never store credentials in source control.
- All SQL lives in `dao.py`, using bind variables throughout to avoid
  SQL injection.
- `oracledb` connects in **thin mode** by default (pure Python, no
  Oracle Client libs needed). If you need **thick mode** (e.g. for
  certain older DB versions or specific features), call
  `oracledb.init_oracle_client()` at the top of `db_config.py` — see
  the [python-oracledb docs](https://python-oracledb.readthedocs.io/).
