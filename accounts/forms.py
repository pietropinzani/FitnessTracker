from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import CoachRequest, User


class BootstrapFormMixin:
    """Adds the Bootstrap 'form-control' class to every field widget
    that doesn't already define one, so templates stay simple."""

    def _style_fields(self):
        for field in self.fields.values():
            existing = field.widget.attrs.get('class', '')
            if 'form-control' not in existing and 'form-check-input' not in existing:
                field.widget.attrs['class'] = (existing + ' form-control').strip()


class RegistrationForm(BootstrapFormMixin, UserCreationForm):
    """Public registration form. Always creates a standard user account;
    coach accounts are created by the site administrator."""

    email = forms.EmailField(required=True)
    date_of_birth = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
    )
    height_cm = forms.IntegerField(required=False, min_value=50, max_value=272)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'date_of_birth', 'height_cm')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('This email address is already registered.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.ROLE_USER
        user.email = self.cleaned_data['email']
        user.date_of_birth = self.cleaned_data.get('date_of_birth')
        user.height_cm = self.cleaned_data.get('height_cm')
        if commit:
            user.save()
        return user


class ProfileForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = (
            'profile_picture', 'first_name', 'last_name', 'email', 'bio',
            'specialties', 'height_cm', 'date_of_birth',
        )
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3}),
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'specialties': forms.TextInput(attrs={'placeholder': 'e.g. running, weight loss, strength training'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Specialties only make sense for coaches; hide the field entirely
        # for standard users instead of showing an irrelevant input.
        if not (self.instance and self.instance.is_coach()):
            self.fields.pop('specialties', None)
        self._style_fields()

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('This email address is already registered.')
        return email


class CoachRequestForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = CoachRequest
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Optional: tell the coach about your goals...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['message'].required = False
        self._style_fields()
