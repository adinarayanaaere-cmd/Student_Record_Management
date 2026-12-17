from django import forms

from .models import Student


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            "roll_number",
            "student_name",
            "age",
            "gender",
            "department",
            "email",
            "phone",
            "marks",
        ]
        widgets = {
            "age": forms.NumberInput(attrs={"min": 0}),
            "marks": forms.NumberInput(attrs={"min": 0, "max": 100, "step": "0.01"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = (
                "form-select" if isinstance(field.widget, forms.Select) else "form-control"
            )
