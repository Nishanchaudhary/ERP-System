from datetime import datetime

from django.contrib import admin, messages
from django.shortcuts import render, redirect
from django.urls import path, reverse
from django.utils import timezone
from django.utils.html import format_html

from unfold.admin import ModelAdmin

from apps.hr.models import Department, Designation, Employee, Attendance, Payroll


@admin.register(Department)
class DepartmentAdmin(ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Designation)
class DesignationAdmin(ModelAdmin):
    list_display = ("title", "department")
    list_filter = ("department",)
    search_fields = ("title",)


@admin.register(Employee)
class EmployeeAdmin(ModelAdmin):
    list_display = ("employee_id", "full_name", "department", "designation", "status", "hire_date", "salary")
    list_filter = ("department", "designation", "status")
    search_fields = ("employee_id", "full_name", "email", "phone")
    autocomplete_fields = ("user", "department", "designation")


@admin.register(Attendance)
class AttendanceAdmin(ModelAdmin):
    list_display = ("employee", "date", "status", "check_in", "check_out")
    list_filter = ("status", "date")
    search_fields = ("employee__full_name",)
    date_hierarchy = "date"
    autocomplete_fields = ("employee",)

    # Renders a small "Bulk Attendance" button above the changelist (see the
    # template referenced below), linking through to the checkbox-list view.
    list_before_template = "hr/bulk_attendance_button.html"

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                "bulk-attendance/",
                self.admin_site.admin_view(self.bulk_attendance_view),
                name="hr_attendance_bulk",
            ),
        ]
        return custom_urls + urls

    def bulk_attendance_view(self, request):
        """One page listing every active employee with a checkbox.

        Ticked  -> marked Present for the selected date.
        Unticked -> marked Absent for the selected date.
        Saving upserts an Attendance row per employee for that date.
        """
        date_str = request.POST.get("date") or request.GET.get("date")
        if date_str:
            try:
                selected_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            except ValueError:
                selected_date = timezone.now().date()
        else:
            selected_date = timezone.now().date()

        employees = Employee.objects.filter(status="active").order_by("full_name")

        if request.method == "POST":
            present_ids = set(request.POST.getlist("present"))
            present_count = 0
            for emp in employees:
                is_present = str(emp.pk) in present_ids
                Attendance.objects.update_or_create(
                    employee=emp,
                    date=selected_date,
                    defaults={"status": "present" if is_present else "absent"},
                )
                if is_present:
                    present_count += 1
            total = employees.count()
            self.message_user(
                request,
                f"Attendance saved for {selected_date}: {present_count} present, "
                f"{total - present_count} absent.",
                level=messages.SUCCESS,
            )
            return redirect(f"{reverse('admin:hr_attendance_bulk')}?date={selected_date.isoformat()}")

        # Pre-tick whoever is already marked Present for the selected date,
        # so re-opening a past date shows its current state.
        already_present = set(
            Attendance.objects.filter(date=selected_date, status="present").values_list("employee_id", flat=True)
        )
        rows = [{"employee": emp, "is_present": emp.pk in already_present} for emp in employees]

        context = {
            **self.admin_site.each_context(request),
            "title": "Bulk Attendance",
            "opts": Attendance._meta,
            "selected_date": selected_date,
            "rows": rows,
        }
        return render(request, "hr/bulk_attendance.html", context)


@admin.register(Payroll)
class PayrollAdmin(ModelAdmin):
    list_display = ("employee", "month", "basic_salary", "bonus", "deductions", "net_salary", "status")
    list_filter = ("status", "month")
    search_fields = ("employee__full_name",)
    autocomplete_fields = ("employee",)
    readonly_fields = ("net_salary",)
