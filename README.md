# ERP System — Django + Unfold Admin

A complete, working Enterprise Resource Planning (ERP) system built with **Django 6** and
**[django-unfold](https://unfoldadmin.com/)** for a modern admin UI. Ships with SQLite for
zero-config local development and drop-in MySQL support for production.

This is a real, runnable project: migrations apply cleanly, demo data seeds successfully,
and every module below was manually verified (dashboard render, CRUD pages, PDF generation,
JSON report endpoints, email notifications).

## Features

| Module | What it covers |
|---|---|
| **Authentication & RBAC** | Custom `User` model, role field synced to Django Groups, `setup_rbac` command provisioning permission sets per role (Admin, Manager, Sales, Purchase, Accountant, Inventory, HR, Employee) |
| **Multi-Role Admin Panel** | Unfold-powered admin with custom sidebar navigation, branding, colors, and a dashboard homepage |
| **CRM** | Customers, interactions/notes timeline, lead → active lifecycle, assigned sales reps |
| **Supplier Management** | Supplier records, ratings, payment terms, status |
| **Product & Inventory** | Categories, warehouses, products, per-warehouse stock levels, full stock movement ledger (in/out/adjustment), low-stock detection |
| **Purchases** | Purchase orders with line items, auto-numbering, tax/total calculation, "Mark as received" bulk action that posts stock movements |
| **Sales & Orders** | Sales orders with line items, auto totals, "Mark as shipped" action that deducts stock, order status tracking |
| **Invoicing & PDF** | One-click invoice generation from an order, professional PDF via ReportLab (view or download), payments recorded against invoices with automatic balance/status updates |
| **Expense & Income / Accounting** | Chart of accounts, expense & income categories, ledger transactions, running account balances |
| **Employee Management** | Departments, designations, employees, attendance, payroll with auto net-salary calculation |
| **Reports & Dashboard Analytics** | KPI cards (sales, profit, outstanding invoices, customers/products) + Chart.js charts (sales trend, order status, top products, expense breakdown), also exposed as JSON at `/reports/` |
| **Email Notifications** | Order received / shipped, payment received — sent automatically via Django signals and model hooks (console backend by default, SMTP-ready) |
| **PDF Generation** | Invoice PDFs generated on the fly with ReportLab, no external binaries required |
| **MySQL Integration** | Toggle with one `.env` variable; uses PyMySQL so no system MySQL client libraries are required |

## Project layout

```
erp_system/
├── manage.py
├── requirements.txt
├── .env.example
├── erp_system/          # settings, urls, wsgi/asgi, Unfold config
├── apps/
│   ├── accounts/        # custom User, RBAC, audit log, setup_rbac command
│   ├── dashboard/        # Unfold DASHBOARD_CALLBACK
│   ├── crm/              # Customer, CustomerInteraction
│   ├── suppliers/        # Supplier
│   ├── inventory/        # Category, Warehouse, Product, StockLevel, StockMovement
│   ├── purchases/        # PurchaseOrder, PurchaseOrderItem
│   ├── sales/             # SalesOrder, SalesOrderItem, Invoice, Payment, PDF generator
│   ├── accounting/        # Account, Expense, Income, Transaction
│   ├── hr/                # Department, Designation, Employee, Attendance, Payroll
│   └── reports/           # KPI/chart aggregation services + JSON endpoints + demo seeder
├── templates/admin/index.html   # Custom Unfold dashboard (KPIs + Chart.js)
└── static/, media/
```

## Quick start (SQLite, zero config)

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env              # defaults already work out of the box

python manage.py migrate
python manage.py createsuperuser
python manage.py setup_rbac       # provisions role-based permission groups

# Optional: populate the dashboard/charts with realistic sample data
python manage.py seed_demo_data

python manage.py runserver
```

Visit `http://127.0.0.1:8000/admin/` and log in with the superuser you created.

## Switching to MySQL

1. Create a database: `CREATE DATABASE erp_db CHARACTER SET utf8mb4;`
2. In `.env`, set:
   ```
   DB_ENGINE=mysql
   DB_NAME=erp_db
   DB_USER=your_mysql_user
   DB_PASSWORD=your_mysql_password
   DB_HOST=127.0.0.1
   DB_PORT=3306
   ```
3. Re-run `python manage.py migrate`.

The project uses `PyMySQL` (pure Python) as the MySQL driver, so no system-level
`libmysqlclient` / `mysqlclient` build is required — it works the same on Windows,
macOS, and Linux.

## Email notifications

By default, emails print to the console (`EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend`)
so you can see notifications while developing. To send real emails, set SMTP credentials
in `.env` (e.g. Gmail app password) and change `EMAIL_BACKEND` to
`django.core.mail.backends.smtp.EmailBackend`.

Notifications currently fire on:
- New sales order created
- Sales order marked as shipped
- Payment received against an invoice

## Generating invoice PDFs

Every `Invoice` has a **View** / **Download** button in the admin list (and change page),
which streams a ReportLab-generated PDF at `/sales/invoice/<id>/pdf/`. No LibreOffice,
wkhtmltopdf, or headless browser is required — pure Python PDF generation.

## Role-Based Access Control (RBAC)

- `User.role` drives a matching Django `Group` (kept in sync via a signal).
- `python manage.py setup_rbac` assigns each group's model-level permissions
  (e.g. the "Sales Team" group only gets permissions on CRM, Sales, and Inventory models).
- For finer control, edit `apps/accounts/management/commands/setup_rbac.py` and re-run the command.
- Superusers/`Administrators` always have full access regardless of group permissions.

## Dashboard & Reports

The Unfold admin homepage (`templates/admin/index.html`) is a custom template that:
- Extends Unfold's `admin/base.html` (keeps sidebar, branding, dark mode, search)
- Pulls KPI numbers and chart datasets from `apps/reports/services.py` via
  `UNFOLD["DASHBOARD_CALLBACK"]`
- Renders 4 Chart.js charts (sales trend, order status split, top products, expense breakdown)

The same aggregation functions are also exposed as JSON at:
- `/reports/sales-chart/?days=30`
- `/reports/top-products/?limit=5`
- `/reports/expense-breakdown/`
- `/reports/order-status/`

so you can build a separate frontend or export the data elsewhere if needed.

## Notes & next steps for production

- Set `DEBUG=False`, a real `SECRET_KEY`, and proper `ALLOWED_HOSTS` in `.env`.
- Put this behind Gunicorn/uWSGI + Nginx (or similar) — the Django dev server is for local use only.
- Configure `django-import-export` (already installed) on any admin class where you want
  CSV/Excel import/export — see Unfold + import-export docs.
- Consider adding `django-guardian` (Unfold has an integration) if you need per-object
  permissions beyond the group-based RBAC included here.
- Run `python manage.py collectstatic` before deploying.

## License

Provided as a learning / starter codebase — adapt freely for your own projects.
