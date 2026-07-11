import json
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.serializers.json import DjangoJSONEncoder
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import (
    CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView,
)

from .forms import CoachFeedbackForm, GoalForm, ProgressEntryForm, WorkoutForm
from .models import CoachFeedback, Goal, ProgressEntry, Workout


# ---------------------------------------------------------------------------
# Shared permission mixins
# ---------------------------------------------------------------------------

class OwnerQuerysetMixin:
    """Limits list/detail querysets to objects owned by the current user."""

    def get_queryset(self):
        qs = super().get_queryset()
        return qs.filter(user=self.request.user)


class OwnerRequiredMixin(UserPassesTestMixin):
    """Object-level permission check: only the owner may update/delete."""

    def test_func(self):
        obj = self.get_object()
        return obj.user_id == self.request.user.id

    def handle_no_permission(self):
        messages.error(self.request, 'You do not have permission to perform this action.')
        return redirect('workouts:dashboard')


class CoachRequiredMixin(UserPassesTestMixin):
    """Restricts a view to users with the 'coach' role."""

    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_coach()

    def handle_no_permission(self):
        messages.error(self.request, 'This page is only available to coaches.')
        return redirect('workouts:dashboard')


class GoalAccessMixin(UserPassesTestMixin):
    """Object-level permission check for goals: the goal's owner may always
    edit/delete it, and so may the coach currently assigned to that owner -
    coaches can add goals for their athletes, so they should be able to
    correct or remove them too."""

    def test_func(self):
        goal = self.get_object()
        user = self.request.user
        if goal.user_id == user.id:
            return True
        return user.is_coach() and goal.user.coach_id == user.id

    def handle_no_permission(self):
        messages.error(self.request, 'You do not have permission to perform this action.')
        return redirect('workouts:dashboard')


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

class DashboardView(TemplateView):
    template_name = 'workouts/dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        if user.is_authenticated:
            if user.is_coach():
                ctx['assigned_users'] = user.assigned_users.all()
            else:
                ctx['workout_count'] = user.workouts.count()
                ctx['active_goals'] = user.goals.filter(status='active').count()
                ctx['latest_progress'] = user.progress_entries.order_by('-date').first()
                ctx['recent_workouts'] = user.workouts.all()[:5]
                ctx['workout_streak'] = self._compute_streak(user)
                ctx['weekly_calories'] = self._compute_weekly_calories(user)
        return ctx

    @staticmethod
    def _compute_streak(user):
        """Consecutive days with at least one logged workout, counting back
        from today (or from yesterday, if there's no workout today yet)."""
        workout_dates = set(user.workouts.values_list('date', flat=True))
        if not workout_dates:
            return 0
        day = timezone.localdate()
        if day not in workout_dates:
            day -= timedelta(days=1)
        streak = 0
        while day in workout_dates:
            streak += 1
            day -= timedelta(days=1)
        return streak

    @staticmethod
    def _compute_weekly_calories(user):
        week_start = timezone.localdate() - timedelta(days=6)
        total = user.workouts.filter(date__gte=week_start).aggregate(
            total=Sum('calories_burned')
        )['total']
        return total or 0


# ---------------------------------------------------------------------------
# Workouts (full CRUD - the main resource of the app)
# ---------------------------------------------------------------------------

class WorkoutListView(LoginRequiredMixin, OwnerQuerysetMixin, ListView):
    model = Workout
    template_name = 'workouts/workout_list.html'
    context_object_name = 'workouts'
    paginate_by = 10


class WorkoutDetailView(LoginRequiredMixin, DetailView):
    model = Workout
    template_name = 'workouts/workout_detail.html'
    context_object_name = 'workout'

    def get_queryset(self):
        user = self.request.user
        if user.is_coach():
            return Workout.objects.filter(Q(user=user) | Q(user__coach=user))
        return Workout.objects.filter(user=user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['feedback_form'] = CoachFeedbackForm()
        ctx['feedback_list'] = self.object.feedback.all()
        return ctx

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        if not request.user.is_coach():
            messages.error(request, 'Only coaches can leave feedback.')
            return redirect(self.object.get_absolute_url())
        form = CoachFeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.workout = self.object
            feedback.coach = request.user
            feedback.save()
            messages.success(request, 'Feedback added.')
            return redirect(self.object.get_absolute_url())
        ctx = self.get_context_data(object=self.object)
        ctx['feedback_form'] = form
        return self.render_to_response(ctx)


class WorkoutCreateView(LoginRequiredMixin, CreateView):
    model = Workout
    form_class = WorkoutForm
    template_name = 'workouts/workout_form.html'
    success_url = reverse_lazy('workouts:workout-list')

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, 'Workout logged successfully.')
        return super().form_valid(form)


class WorkoutUpdateView(LoginRequiredMixin, OwnerRequiredMixin, UpdateView):
    model = Workout
    form_class = WorkoutForm
    template_name = 'workouts/workout_form.html'
    success_url = reverse_lazy('workouts:workout-list')

    def form_valid(self, form):
        messages.success(self.request, 'Workout updated.')
        return super().form_valid(form)


class WorkoutDeleteView(LoginRequiredMixin, OwnerRequiredMixin, DeleteView):
    model = Workout
    template_name = 'workouts/workout_confirm_delete.html'
    success_url = reverse_lazy('workouts:workout-list')

    def form_valid(self, form):
        messages.success(self.request, 'Workout deleted.')
        return super().form_valid(form)


# ---------------------------------------------------------------------------
# Goals
# ---------------------------------------------------------------------------

class GoalListView(LoginRequiredMixin, OwnerQuerysetMixin, ListView):
    model = Goal
    template_name = 'workouts/goal_list.html'
    context_object_name = 'goals'

    def get_queryset(self):
        # Goals with the furthest (largest) target date first; goals with no
        # target date at all are pushed to the end.
        return super().get_queryset().order_by('-target_date')


class GoalCreateView(LoginRequiredMixin, CreateView):
    model = Goal
    form_class = GoalForm
    template_name = 'workouts/goal_form.html'
    success_url = reverse_lazy('workouts:goal-list')

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, 'Goal created.')
        return super().form_valid(form)


class GoalUpdateView(LoginRequiredMixin, GoalAccessMixin, UpdateView):
    model = Goal
    form_class = GoalForm
    template_name = 'workouts/goal_form.html'

    def get_success_url(self):
        if self.request.user.is_coach() and self.object.user_id != self.request.user.id:
            return reverse('workouts:athlete-detail', kwargs={'athlete_id': self.object.user_id})
        return reverse('workouts:goal-list')

    def form_valid(self, form):
        messages.success(self.request, 'Goal updated.')
        return super().form_valid(form)


class GoalDeleteView(LoginRequiredMixin, GoalAccessMixin, DeleteView):
    model = Goal
    template_name = 'workouts/goal_confirm_delete.html'

    def get_success_url(self):
        if self.request.user.is_coach() and self.object.user_id != self.request.user.id:
            return reverse('workouts:athlete-detail', kwargs={'athlete_id': self.object.user_id})
        return reverse('workouts:goal-list')


class GoalMarkStatusView(LoginRequiredMixin, View):
    """Quick action from the goals list: mark a goal as achieved or abandoned
    without going through the full edit form."""

    valid_statuses = {'achieved', 'abandoned', 'active'}

    def post(self, request, pk, status):
        goal = get_object_or_404(Goal, pk=pk)
        if goal.user_id != request.user.id:
            messages.error(request, 'You do not have permission to perform this action.')
            return redirect('workouts:goal-list')

        if status not in self.valid_statuses:
            messages.error(request, 'Invalid goal status.')
            return redirect('workouts:goal-list')

        goal.status = status
        goal.save(update_fields=['status'])

        if status == 'achieved':
            messages.success(request, f'"{goal.title}" marked as achieved.')
        elif status == 'abandoned':
            messages.warning(request, f'"{goal.title}" marked as abandoned.')
        else:
            messages.info(request, f'"{goal.title}" is active again.')
        return redirect('workouts:goal-list')


# ---------------------------------------------------------------------------
# Progress entries
# ---------------------------------------------------------------------------

class ProgressListView(LoginRequiredMixin, OwnerQuerysetMixin, ListView):
    model = ProgressEntry
    template_name = 'workouts/progress_list.html'
    context_object_name = 'entries'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        entries = list(self.get_queryset().order_by('date'))
        ctx['chart_labels'] = json.dumps(
            [e.date.strftime('%Y-%m-%d') for e in entries], cls=DjangoJSONEncoder
        )
        ctx['chart_data'] = json.dumps(
            [float(e.weight_kg) for e in entries], cls=DjangoJSONEncoder
        )
        ctx['chart_body_fat'] = json.dumps(
            [float(e.body_fat_percent) if e.body_fat_percent is not None else None for e in entries],
            cls=DjangoJSONEncoder,
        )
        return ctx


class ProgressCreateView(LoginRequiredMixin, CreateView):
    model = ProgressEntry
    form_class = ProgressEntryForm
    template_name = 'workouts/progress_form.html'
    success_url = reverse_lazy('workouts:progress-list')

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, 'Progress entry added.')
        return super().form_valid(form)


class ProgressDeleteView(LoginRequiredMixin, OwnerRequiredMixin, DeleteView):
    model = ProgressEntry
    template_name = 'workouts/progress_confirm_delete.html'
    success_url = reverse_lazy('workouts:progress-list')


# ---------------------------------------------------------------------------
# Coach dashboard
# ---------------------------------------------------------------------------

class CoachDashboardView(LoginRequiredMixin, CoachRequiredMixin, TemplateView):
    template_name = 'workouts/coach_dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['assigned_users'] = self.request.user.assigned_users.all()
        return ctx


class AthleteDetailView(LoginRequiredMixin, CoachRequiredMixin, DetailView):
    """Full profile of one of the coach's athletes: complete workout
    history, all goals, and a progress chart (weight/body fat) - the
    coach's equivalent of the athlete's own dashboard/progress pages."""

    model = get_user_model()
    template_name = 'workouts/athlete_detail.html'
    context_object_name = 'athlete'
    pk_url_kwarg = 'athlete_id'

    def get_queryset(self):
        # Restricting to the coach's own assigned_users enforces the
        # permission check: this 404s for any athlete not actually coached
        # by the current user.
        return self.request.user.assigned_users.all()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        athlete = self.object
        ctx['workouts'] = athlete.workouts.all()
        ctx['goals'] = athlete.goals.all()

        entries = list(athlete.progress_entries.all().order_by('date'))
        ctx['has_progress'] = bool(entries)
        ctx['chart_labels'] = json.dumps(
            [e.date.strftime('%Y-%m-%d') for e in entries], cls=DjangoJSONEncoder
        )
        ctx['chart_data'] = json.dumps(
            [float(e.weight_kg) for e in entries], cls=DjangoJSONEncoder
        )
        ctx['chart_body_fat'] = json.dumps(
            [float(e.body_fat_percent) if e.body_fat_percent is not None else None for e in entries],
            cls=DjangoJSONEncoder,
        )
        return ctx


class CoachGoalCreateView(LoginRequiredMixin, CoachRequiredMixin, CreateView):
    """Lets a coach add a goal directly to one of their assigned athletes."""

    model = Goal
    form_class = GoalForm
    template_name = 'workouts/goal_form.html'
    success_url = reverse_lazy('workouts:coach-dashboard')

    def dispatch(self, request, *args, **kwargs):
        # get_object_or_404 on the coach's own assigned_users queryset:
        # this 404s if the athlete isn't actually assigned to this coach,
        # enforcing the permission check the same way the rest of the app does.
        if request.user.is_authenticated and request.user.is_coach():
            self.athlete = get_object_or_404(
                request.user.assigned_users, pk=kwargs['athlete_id']
            )
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.user = self.athlete
        messages.success(self.request, f'Goal added for {self.athlete.username}.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['athlete'] = self.athlete
        return ctx
