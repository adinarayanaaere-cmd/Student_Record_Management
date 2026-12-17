from django.test import TestCase
from django.urls import reverse

from .forms import StudentForm
from .models import Student


class StudentViewsTests(TestCase):
    def setUp(self):
        self.student = Student.objects.create(
            roll_number="STU-001",
            student_name="Ava Patel",
            age=20,
            gender=Student.Gender.FEMALE,
            department="Computer Science",
            email="ava@example.com",
            phone="555-0101",
            marks="87.50",
        )

    def test_search_matches_name_or_roll_number(self):
        name_response = self.client.get(reverse("students:student_list"), {"q": "ava"})
        self.assertContains(name_response, "Ava Patel")
        self.assertEqual(name_response.context["total_students"], 1)
        self.assertTemplateUsed(name_response, "student_list.html")
        self.assertContains(name_response, 'href="/static/css/style.css"')
        self.assertContains(name_response, "Roll Number")
        self.assertContains(name_response, 'name="q"')
        self.assertContains(name_response, 'name="csrfmiddlewaretoken"')

        roll_response = self.client.get(reverse("students:student_list"), {"q": "STU-001"})
        self.assertContains(roll_response, "Ava Patel")

        missing_response = self.client.get(reverse("students:student_list"), {"q": "missing"})
        self.assertContains(missing_response, "No students found matching")

    def test_create_update_and_delete_student(self):
        create_page = self.client.get(reverse("students:add_student"))
        self.assertFalse(create_page.context["form"].is_bound)
        self.assertTemplateUsed(create_page, "add_student.html")
        self.assertContains(create_page, "Add New Student")
        self.assertContains(create_page, "Save Student")
        self.assertContains(create_page, 'name="csrfmiddlewaretoken"')
        for field_name in StudentForm.Meta.fields:
            self.assertContains(create_page, f'name="{field_name}"')
        self.assertContains(create_page, 'class="form-control"')
        self.assertContains(create_page, 'class="form-select"')
        self.assertContains(
            create_page,
            reverse("students:student_list"),
        )

        create_response = self.client.post(
            reverse("students:add_student"),
            {
                "roll_number": "STU-002",
                "student_name": "Noah Singh",
                "age": "19",
                "gender": Student.Gender.MALE,
                "department": "Physics",
                "email": "noah@example.com",
                "phone": "555-0102",
                "marks": "91.25",
            },
        )
        self.assertRedirects(create_response, reverse("students:student_list"))
        student = Student.objects.get(roll_number="STU-002")
        self.assertEqual(student.student_name, "Noah Singh")

        edit_page = self.client.get(
            reverse("students:edit_student", kwargs={"student_id": student.pk})
        )
        self.assertEqual(edit_page.context["form"].instance, student)
        self.assertTemplateUsed(edit_page, "edit_student.html")
        self.assertContains(edit_page, "Edit Student")
        self.assertContains(edit_page, "Update Student")
        self.assertContains(edit_page, 'name="csrfmiddlewaretoken"')
        self.assertContains(edit_page, 'value="Noah Singh"')

        update_response = self.client.post(
            reverse("students:edit_student", kwargs={"student_id": student.pk}),
            {
                "roll_number": "STU-002",
                "student_name": "Noah Kumar",
                "age": "20",
                "gender": Student.Gender.MALE,
                "department": "Physics",
                "email": "noah@example.com",
                "phone": "555-0102",
                "marks": "92.00",
            },
        )
        self.assertRedirects(update_response, reverse("students:student_list"))
        student.refresh_from_db()
        self.assertEqual(student.student_name, "Noah Kumar")

        delete_url = reverse("students:delete_student", kwargs={"student_id": student.pk})
        confirm_response = self.client.get(delete_url)
        self.assertEqual(confirm_response.status_code, 200)
        self.assertTrue(Student.objects.filter(pk=student.pk).exists())

        delete_response = self.client.post(
            delete_url
        )
        self.assertRedirects(delete_response, reverse("students:student_list"))
        self.assertFalse(Student.objects.filter(pk=student.pk).exists())

    def test_invalid_student_submission_shows_error_message(self):
        response = self.client.post(
            reverse("students:add_student"),
            {"marks": "100.01"},
        )

        self.assertContains(response, "Please correct the errors below.")
        self.assertContains(response, "alert-danger")
        self.assertEqual(Student.objects.count(), 1)

    def test_marks_validation_allows_bounds_and_rejects_out_of_range_values(self):
        data = {
            "roll_number": "STU-003",
            "student_name": "Mia Chen",
            "age": 18,
            "gender": Student.Gender.OTHER,
            "department": "Mathematics",
            "email": "mia@example.com",
            "phone": "555-0103",
        }

        for value in ("0", "100"):
            form = StudentForm(data={**data, "marks": value})
            self.assertTrue(form.is_valid(), form.errors)

        for value in ("-0.01", "100.01"):
            form = StudentForm(data={**data, "marks": value})
            self.assertFalse(form.is_valid())
            self.assertIn("marks", form.errors)
