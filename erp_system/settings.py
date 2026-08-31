"""
Django settings for the ERP System project.
Built with Django + django-unfold (admin UI) + MySQL (production) / SQLite (dev fallback).
"""
from pathlib import Path
from decouple import config, Csv

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = config("SECRET_KEY", default="django-insecure-change-this-in-production-#erp#")
DEBUG = config("DEBUG", default=True, cast=bool)
ALLOWED_HOSTS = config("ALLOWED_HOSTS", default="localhost,127.0.0.1", cast=Csv())

INSTALLED_APPS = [
    # Unfold must be listed BEFORE django.contrib.admin
    "unfold",
    "unfold.contrib.filters",
    "unfold.contrib.forms",
    "unfold.contrib.import_export",

    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    "import_export",

    # ERP apps
    "apps.accounts",
    "apps.dashboard",
    "apps.crm",
    "apps.suppliers",
    "apps.inventory",
    "apps.purchases",
    "apps.sales",
    "apps.accounting",
    "apps.hr",
    "apps.reports",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "erp_system.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "erp_system.wsgi.application"
ASGI_APPLICATION = "erp_system.asgi.application"

# ---------------------------------------------------------------------------
# Database
# Defaults to SQLite for zero-config local development.
# Set DB_ENGINE=mysql in .env to use MySQL (see README for setup).
# ---------------------------------------------------------------------------
if config("DB_ENGINE", default="sqlite") == "mysql":
    import pymysql
    pymysql.install_as_MySQLdb()
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.mysql",
            "NAME": config("DB_NAME", default="erp_db"),
            "USER": config("DB_USER", default="root"),
            "PASSWORD": config("DB_PASSWORD", default=""),
            "HOST": config("DB_HOST", default="127.0.0.1"),
            "PORT": config("DB_PORT", default="3306"),
            "OPTIONS": {"charset": "utf8mb4"},
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

AUTH_USER_MODEL = "accounts.User"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = config("TIME_ZONE", default="UTC")
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "/admin/login/"
LOGIN_REDIRECT_URL = "/admin/"
LOGOUT_REDIRECT_URL = "/admin/login/"

# ---------------------------------------------------------------------------
# Email (Income/Sales notifications). Defaults to console backend for dev.
# ---------------------------------------------------------------------------
EMAIL_BACKEND = config(
    "EMAIL_BACKEND", default="django.core.mail.backends.console.EmailBackend"
)
EMAIL_HOST = config("EMAIL_HOST", default="smtp.gmail.com")
EMAIL_PORT = config("EMAIL_PORT", default=587, cast=int)
EMAIL_USE_TLS = config("EMAIL_USE_TLS", default=True, cast=bool)
EMAIL_HOST_USER = config("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = config("EMAIL_HOST_PASSWORD", default="")
DEFAULT_FROM_EMAIL = config("DEFAULT_FROM_EMAIL", default="ERP System <noreply@erp.local>")

# ---------------------------------------------------------------------------
# Company info used on invoices / PDFs
# ---------------------------------------------------------------------------
COMPANY_NAME = config("COMPANY_NAME", default="Nishantechlabs Pvt Ltd")
COMPANY_ADDRESS = config("COMPANY_ADDRESS", default="Ghodaghodi-2, Kailali, Nepal")

# ---------------------------------------------------------------------------
# Unfold admin configuration
# ---------------------------------------------------------------------------
from django.templatetags.static import static  # noqa: E402
from django.urls import reverse_lazy  # noqa: E402

UNFOLD = {
    "SITE_TITLE": "ERP System",
    "SITE_HEADER": "ERP System",
    "SITE_SUBHEADER": "Enterprise Resource Planning",
    "SITE_SYMBOL": "apartment",
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "INDEX_TITLE": "Welcome to ERP System Dashboard Portal",
    # "SITE_LOGO": {
    #         "light": lambda request: "/static/img/logo.png",
    #         "dark": lambda request: "/static/img/logo.png",
    #     },
    "DASHBOARD_CALLBACK": "apps.dashboard.callback.dashboard_callback",
    
    # =============== EXPORT CONFIGURATION ===============
    "EXPORT": {
        "enabled": True,
        "formats": ["csv", "xlsx", "json"],
    },
    
    # =============== NOTIFICATIONS ===============
    "NOTIFICATIONS": {
        "enabled": True,
        "position": "top-right",
        "timeout": 5000,
    },
    
    # =============== ACTIONS CONFIGURATION ===============
    "ACTIONS": {
        "dropdown": True,
        "selection_counter": True,
    },
    
    # =============== FORMS CONFIGURATION ===============
    "FORMS": {
        "help_text": "tooltip",
        "show_required": True,
    },
    
    # =============== COLOR SCHEME ===============
    "COLORS": {
        "primary": {
            "50": "238 242 255", "100": "224 231 255", "200": "199 210 254",
            "300": "165 180 252", "400": "129 140 248", "500": "99 102 241",
            "600": "79 70 229", "700": "67 56 202", "800": "55 48 163",
            "900": "49 46 129", "950": "30 27 75",
        },
        "gray": {
            "50": "249 250 251",
            "100": "243 244 246",
            "200": "229 231 235",
            "300": "209 213 219",
            "400": "156 163 175",
            "500": "107 114 128",
            "600": "75 85 99",
            "700": "55 65 81",
            "800": "31 41 55",
            "900": "17 24 39",
        }
    },
    
    # =============== SIDEBAR CONFIGURATION ===============
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": True,
        "navigation": [
            {
                "title": "Overview",
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": "Dashboard", 
                        "icon": "dashboard", 
                        "link": reverse_lazy("admin:index"),
                    },
                ],
            },
            {
                "title": "CRM & Sales",
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": "Customers", 
                        "icon": "groups", 
                        "link": reverse_lazy("admin:crm_customer_changelist"),
                    },
                    {
                        "title": "Sales Orders", 
                        "icon": "shopping_cart", 
                        "link": reverse_lazy("admin:sales_salesorder_changelist"),
                    },
                    {
                        "title": "Invoices", 
                        "icon": "receipt_long", 
                        "link": reverse_lazy("admin:sales_invoice_changelist"),
                    },
                    {
                        "title": "Payments", 
                        "icon": "payments", 
                        "link": reverse_lazy("admin:sales_payment_changelist"),
                    },
                ],
            },
            {
                "title": "Purchasing & Suppliers",
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": "Suppliers", 
                        "icon": "local_shipping", 
                        "link": reverse_lazy("admin:suppliers_supplier_changelist"),
                    },
                    {
                        "title": "Purchase Orders", 
                        "icon": "shopping_bag", 
                        "link": reverse_lazy("admin:purchases_purchaseorder_changelist"),
                    },
                ],
            },
            {
                "title": "Inventory",
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": "Products", 
                        "icon": "inventory_2", 
                        "link": reverse_lazy("admin:inventory_product_changelist"),
                    },
                    {
                        "title": "Categories", 
                        "icon": "category", 
                        "link": reverse_lazy("admin:inventory_category_changelist"),
                    },
                    {
                        "title": "Warehouses", 
                        "icon": "warehouse", 
                        "link": reverse_lazy("admin:inventory_warehouse_changelist"),
                    },
                    {
                        "title": "Stock Movements", 
                        "icon": "sync_alt", 
                        "link": reverse_lazy("admin:inventory_stockmovement_changelist"),
                    },
                ],
            },
            {
                "title": "Accounting",
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": "Accounts", 
                        "icon": "account_balance", 
                        "link": reverse_lazy("admin:accounting_account_changelist"),
                    },
                    {
                        "title": "Expenses", 
                        "icon": "trending_down", 
                        "link": reverse_lazy("admin:accounting_expense_changelist"),
                    },
                    {
                        "title": "Income", 
                        "icon": "trending_up", 
                        "link": reverse_lazy("admin:accounting_income_changelist"),
                    },
                    {
                        "title": "Transactions", 
                        "icon": "swap_horiz", 
                        "link": reverse_lazy("admin:accounting_transaction_changelist"),
                    },
                ],
            },
            {
                "title": "Human Resources",
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": "Employees", 
                        "icon": "badge", 
                        "link": reverse_lazy("admin:hr_employee_changelist"),
                    },
                    {
                        "title": "Attendance", 
                        "icon": "event_available", 
                        "link": reverse_lazy("admin:hr_attendance_changelist"),
                    },
                    {
                        "title": "Payroll", 
                        "icon": "paid", 
                        "link": reverse_lazy("admin:hr_payroll_changelist"),
                    },
                ],
            },
            {
                "title": "Administration",
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": "Users", 
                        "icon": "manage_accounts", 
                        "link": reverse_lazy("admin:accounts_user_changelist"),
                    },
                    {
                        "title": "Groups & Roles", 
                        "icon": "shield", 
                        "link": reverse_lazy("admin:auth_group_changelist"),
                    },
                    {
                        "title": "Audit Log", 
                        "icon": "history", 
                        "link": reverse_lazy("admin:accounts_auditlog_changelist"),
                    },
                ],
            },
        ],
    },
}