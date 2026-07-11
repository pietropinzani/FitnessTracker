from django import forms

from .models import CoachFeedback, Goal, ProgressEntry, Workout


class BootstrapFormMixin:
    def _style_fields(self):
        for field in self.fields.values():
            existing = field.widget.attrs.get('class', '')
            if 'form-control' not in existing:
                field.widget.attrs['class'] = (existing + ' form-control').strip()


class WorkoutForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Workout
        fields = ['workout_type', 'date', 'duration_minutes', 'calories_burned', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()

    def clean_duration_minutes(self):
        duration = self.cleaned_data['duration_minutes']
        if duration <= 0:
            raise forms.ValidationError('Duration must be greater than zero.')
        if duration > 600:
            raise forms.ValidationError('Duration seems unrealistic (maximum 600 minutes).')
        return duration

    def clean_calories_burned(self):
        calories = self.cleaned_data.get('calories_burned')
        if calories is not None and calories < 0:
            raise forms.ValidationError('Calories burned cannot be negative.')
        return calories


class GoalForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Goal
        fields = ['title', 'description', 'target_date', 'status']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'target_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()

    def clean_title(self):
        title = self.cleaned_data['title'].strip()
        if len(title) < 3:
            raise forms.ValidationError('Title must be at least 3 characters long.')
        return title


class ProgressEntryForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = ProgressEntry
        fields = ['date', 'weight_kg', 'body_fat_percent', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()

    def clean_weight_kg(self):
        weight = self.cleaned_data['weight_kg']
        if weight <= 0 or weight > 400:
            raise forms.ValidationError('Please enter a realistic weight in kg.')
        return weight

    def clean_body_fat_percent(self):
        value = self.cleaned_data.get('body_fat_percent')
        if value is not None and not (0 <= value <= 75):
            raise forms.ValidationError('Body fat percentage must be between 0 and 75.')
        return value


class CoachFeedbackForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = CoachFeedback
        fields = ['comment']
        widgets = {'comment': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Leave feedback for this workout...'})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()

    def clean_comment(self):
        comment = self.cleaned_data['comment'].strip()
        if len(comment) < 3:
            raise forms.ValidationError('Feedback must be at least 3 characters long.')
        return comment
