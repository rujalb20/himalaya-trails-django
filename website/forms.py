from django import forms
from .models import Enquiry, Tour
class EnquiryForm(forms.ModelForm):
    class Meta:
        model = Enquiry 
        fields = ['tour', 'name', 'email', 'phone', 'message']
        widgets = {'tour':forms.Select(attrs={'class':'form-select',}),
                   'name': forms.TextInput(attrs={'placeholder': 'Your full name', 'autocomplete': 'name',}),
                   'email': forms.EmailInput(attrs={'placeholder': 'you@example.com', 'autocomplete': 'email',}),
                   'phone': forms.TextInput(attrs={'placeholder': '+91 98765 43210', 'autocomplete': 'tel',}),
                   'message': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Tell us about your travel dates, group size, or questions...',}),}
    def __init__(self, *args, lock_tour=False, **kwargs):
        super().__init__(*args, **kwargs)
        if lock_tour:
            self.fields.pop('tour', None)
        else:
            # Only show active tours in the dropdown
            self.fields['tour'].queryset = Tour.objects.filter(is_active=True)
            self.fields['tour'].empty_label = "General Enquiry (No specific tour)"
