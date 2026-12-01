from django.contrib import admin

from .models import Program, Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("full_name", "program", "year_level")
    search_fields = ("full_name",)
    list_filter = ("program", "year_level")


@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
