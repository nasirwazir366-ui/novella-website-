from django import forms
from .models import Product, Enquiry
import re


class Contact(forms.ModelForm):
    class Meta:
        model = Enquiry
        fields = ["full_name", "email", "phone", "message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["message"].required = True
        self.fields["phone"].label = "Phone (optional)"

    def clean_phone(self):
        value = self.cleaned_data["phone"]
        if value and not 7 <= len(re.sub(r"\D", "", value)) <= 15:
            raise forms.ValidationError("Enter 7 to 15 digits.")
        return value


class Wholesale(Contact):
    products = forms.ModelMultipleChoiceField(
        Product.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        label="Products of interest",
    )

    class Meta(Contact.Meta):
        fields = [
            "full_name",
            "business_name",
            "city",
            "phone",
            "email",
            "business_type",
            "products",
            "estimated_order_quantity",
            "message",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.trade = True
        for name, field in self.fields.items():
            field.required = name != "message"
        self.fields["phone"].label = "Phone number"
        self.fields["message"].label = "Additional message (optional)"
        self.fields["estimated_order_quantity"].widget.attrs[
            "placeholder"
        ] = "Include a unit, e.g. cartons"

    def save(self, commit=True):
        self.instance.interests = ", ".join(
            p.name for p in self.cleaned_data["products"]
        )
        return super().save(commit)
