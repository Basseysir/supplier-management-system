from django import forms
from .models import Supplier


class SupplierForm(forms.ModelForm):

    class Meta:
        model = Supplier

        fields = [
            'company_name',
            'contact_person',
            'email',
            'phone_number',
            'address',
            'category',
            'status',
            'description',
        ]

        widgets = {

            'company_name': forms.TextInput(attrs={
                'placeholder': 'Enter company name',
                'class': 'form-control'
            }),

            'contact_person': forms.TextInput(attrs={
                'placeholder': 'Enter contact person',
                'class': 'form-control'
            }),

            'email': forms.EmailInput(attrs={
                'placeholder': 'Enter email address',
                'class': 'form-control'
            }),

            'phone_number': forms.TextInput(attrs={
                'placeholder': 'Enter phone number',
                'class': 'form-control'
            }),

            'address': forms.Textarea(attrs={
                'placeholder': 'Enter business address',
                'class': 'form-control',
                'rows': 3
            }),

            'category': forms.Select(attrs={
                'class': 'form-control'
            }),

            'status': forms.Select(attrs={
                'class': 'form-control'
            }),

            'description': forms.Textarea(attrs={
                'placeholder': 'Additional supplier information',
                'class': 'form-control',
                'rows': 4
            }),

        }