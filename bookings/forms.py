from django import forms
from .models import Booking

class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['name', 'event_name', 'date', 'email', 'time_start', 'time_end', 'contact', 'sector', 'sector_other', 'requirements', 'reservation_type']
        widgets = {
            'date': forms.HiddenInput(),
            'time_start': forms.TimeInput(attrs={'type': 'time'}),
            'time_end': forms.TimeInput(attrs={'type': 'time'}),
            'reservation_type': forms.HiddenInput(),
        }
        labels = {
            'name': "Requestor's Name",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make requirements mandatory and add placeholder
        self.fields['requirements'].required = True
        self.fields['requirements'].widget.attrs.update({'placeholder': 'Attach request letter'})
        # Ensure other fields are required (except sector_other which is conditional)
        self.fields['sector_other'].required = False

    def clean(self):
        cleaned_data = super().clean()
        sector = cleaned_data.get('sector')
        sector_other = cleaned_data.get('sector_other')

        if sector == 'OTHER' and not sector_other:
            self.add_error('sector_other', 'This field is required when "Other" is selected.')
        return cleaned_data
