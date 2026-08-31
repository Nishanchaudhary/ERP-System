import random
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.crm.models import Customer
from apps.suppliers.models import Supplier
from apps.inventory.models import Category, Warehouse, Product, StockMovement
from apps.purchases.models import PurchaseOrder, PurchaseOrderItem
from apps.sales.models import SalesOrder, SalesOrderItem, Invoice, Payment
from apps.accounting.models import ExpenseCategory, Expense, IncomeCategory, Income
from apps.hr.models import Department, Designation, Employee


class Command(BaseCommand):
    help = "Seeds the database with realistic demo data so the dashboard/charts have data to show."

    def handle(self, *args, **options):
        random.seed(42)
        today = timezone.now().date()

        wh, _ = Warehouse.objects.get_or_create(name="Main Warehouse", defaults={"location": "Central District"})
        cat_names = ["Electronics", "Office Supplies", "Furniture", "Groceries"]
        categories = [Category.objects.get_or_create(name=n)[0] for n in cat_names]

        supplier_names = ["Global Traders Ltd", "Prime Distributors", "Nova Supplies Co"]
        suppliers = [Supplier.objects.get_or_create(name=n, defaults={"email": f"{n.split()[0].lower()}@example.com"})[0]
                     for n in supplier_names]

        products = []
        for i in range(1, 16):
            p, _ = Product.objects.get_or_create(
                sku=f"SKU-{i:04d}",
                defaults=dict(
                    name=f"Product {i}",
                    category=random.choice(categories),
                    supplier=random.choice(suppliers),
                    cost_price=random.randint(10, 200),
                    selling_price=random.randint(220, 500),
                    tax_rate=random.choice([0, 5, 10, 15]),
                    reorder_level=10,
                ),
            )
            products.append(p)
            StockMovement.objects.get_or_create(
                product=p, warehouse=wh, movement_type="in", reason="purchase",
                quantity=random.randint(5, 100), reference="SEED",
            )

        customer_names = ["Acme Corp", "Blue Ocean LLC", "Sunrise Traders", "TechNova Inc", "GreenLeaf Retail"]
        customers = [Customer.objects.get_or_create(
            name=n, defaults={"email": f"{n.split()[0].lower()}@example.com", "status": "active"}
        )[0] for n in customer_names]

        dept, _ = Department.objects.get_or_create(name="Operations")
        desig, _ = Designation.objects.get_or_create(title="Operations Executive", department=dept)
        for i in range(1, 4):
            Employee.objects.get_or_create(
                employee_id=f"EMP-{i:03d}",
                defaults=dict(full_name=f"Employee {i}", department=dept, designation=desig,
                               hire_date=today - timedelta(days=365), salary=1500 + i * 100),
            )

        exp_cat, _ = ExpenseCategory.objects.get_or_create(name="Utilities")
        inc_cat, _ = IncomeCategory.objects.get_or_create(name="Other Income")
        for i in range(15):
            Expense.objects.get_or_create(
                title=f"Expense {i}", category=exp_cat, amount=random.randint(50, 500),
                date=today - timedelta(days=random.randint(0, 29)),
            )
        for i in range(5):
            Income.objects.get_or_create(
                title=f"Misc Income {i}", category=inc_cat, amount=random.randint(100, 1000),
                date=today - timedelta(days=random.randint(0, 29)),
            )

        statuses = ["draft", "confirmed", "shipped", "completed"]
        for i in range(40):
            order_day = today - timedelta(days=random.randint(0, 29))
            so = SalesOrder.objects.create(
                customer=random.choice(customers), warehouse=wh,
                status=random.choice(statuses),
            )
            SalesOrder.objects.filter(pk=so.pk).update(order_date=order_day)
            so.refresh_from_db()
            for _ in range(random.randint(1, 3)):
                prod = random.choice(products)
                SalesOrderItem.objects.create(
                    sales_order=so, product=prod, quantity=random.randint(1, 5),
                    unit_price=prod.selling_price, tax_rate=prod.tax_rate,
                )
            so.recalculate_totals()
            if so.status in ("shipped", "completed"):
                inv, created = Invoice.objects.get_or_create(sales_order=so)
                if random.random() > 0.4:
                    Payment.objects.create(invoice=inv, amount=so.grand_total, method="bank", date=order_day)

        for i in range(3):
            po = PurchaseOrder.objects.create(supplier=random.choice(suppliers), warehouse=wh, status="ordered")
            for _ in range(random.randint(1, 3)):
                prod = random.choice(products)
                PurchaseOrderItem.objects.create(
                    purchase_order=po, product=prod, quantity=random.randint(5, 20),
                    unit_price=prod.cost_price, tax_rate=prod.tax_rate,
                )
            po.recalculate_totals()

        self.stdout.write(self.style.SUCCESS("Demo data seeded successfully."))
