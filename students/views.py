from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_http_methods

from .forms import StudentForm
from .models import Student


@require_GET
def student_list(request):
    query = request.GET.get("q", "").strip()
    students = Student.objects.all()
    if query:
        students = students.filter(
            Q(student_name__icontains=query) | Q(roll_number__icontains=query)
        )
    total_students = Student.objects.count()
    return render(
        request,
        "student_list.html",
        {
            "students": students,
            "query": query,
            "total_students": total_students,
        },
    )


@require_http_methods(["GET", "POST"])
def add_student(request):
    if request.method == "POST":
        form = StudentForm(request.POST)
        if form.is_valid():
            student = form.save()
            messages.success(request, f"{student.student_name} was added.")
            return redirect("students:student_list")
        messages.error(request, "Please correct the errors below.")
    else:
        form = StudentForm()
    return render(
        request,
        "add_student.html",
        {"form": form},
    )


@require_http_methods(["GET", "POST"])
def edit_student(request, student_id):
    student = get_object_or_404(Student, pk=student_id)
    if request.method == "POST":
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            student = form.save()
            messages.success(request, f"{student.student_name} was updated.")
            return redirect("students:student_list")
        messages.error(request, "Please correct the errors below.")
    else:
        form = StudentForm(instance=student)
    return render(
        request,
        "edit_student.html",
        {"form": form, "student": student},
    )


@require_http_methods(["GET", "POST"])
def delete_student(request, student_id):
    student = get_object_or_404(Student, pk=student_id)
    if request.method == "POST":
        name = student.student_name
        student.delete()
        messages.success(request, f"{name} was deleted.")
        return redirect("students:student_list")
    return render(
        request,
        "students/student_confirm_delete.html",
        {"student": student},
    )
