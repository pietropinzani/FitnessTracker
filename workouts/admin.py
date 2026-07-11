from django.contrib import admin

from .models import CoachFeedback, Goal, ProgressEntry, Workout


@admin.register(Workout)
class WorkoutAdmin(admin.ModelAdmin):
    list_display = ('user', 'workout_type', 'date', 'duration_minutes', 'calories_burned')
    list_filter = ('workout_type', 'date')
    search_fields = ('user__username', 'notes')


@admin.register(Goal)
class GoalAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'status', 'target_date')
    list_filter = ('status',)
    search_fields = ('title', 'user__username')


@admin.register(ProgressEntry)
class ProgressEntryAdmin(admin.ModelAdmin):
    list_display = ('user', 'date', 'weight_kg', 'body_fat_percent')
    list_filter = ('date',)
    search_fields = ('user__username',)


@admin.register(CoachFeedback)
class CoachFeedbackAdmin(admin.ModelAdmin):
    list_display = ('coach', 'workout', 'created_at')
    search_fields = ('coach__username', 'workout__user__username')
