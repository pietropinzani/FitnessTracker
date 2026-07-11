from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from .forms import CoachRequestForm, ProfileForm, RegistrationForm
from .models import CoachRequest, User


class RegisterView(CreateView):
    model = User
    form_class = RegistrationForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('accounts:login')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Account created successfully. You can now log in.')
        return response


class ProfileView(LoginRequiredMixin, DetailView):
    model = User
    template_name = 'accounts/profile.html'
    context_object_name = 'profile_user'

    def get_object(self, queryset=None):
        return self.request.user


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = ProfileForm
    template_name = 'accounts/profile_form.html'
    success_url = reverse_lazy('accounts:profile')

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, 'Profile updated.')
        return super().form_valid(form)


# ---------------------------------------------------------------------------
# Coach search and coaching requests
# ---------------------------------------------------------------------------

class StandardUserRequiredMixin(UserPassesTestMixin):
    """Restricts a view to users with the 'user' (standard) role."""

    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_standard_user()

    def handle_no_permission(self):
        messages.error(self.request, 'This page is only available to standard users.')
        return redirect('workouts:dashboard')


class CoachOnlyMixin(UserPassesTestMixin):
    """Restricts a view to users with the 'coach' role."""

    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_coach()

    def handle_no_permission(self):
        messages.error(self.request, 'This page is only available to coaches.')
        return redirect('workouts:dashboard')


class CoachListView(LoginRequiredMixin, StandardUserRequiredMixin, ListView):
    """Lets a standard user search for a coach by specialty, username or bio."""

    model = User
    template_name = 'accounts/coach_list.html'
    context_object_name = 'coaches'

    def get_queryset(self):
        qs = User.objects.filter(role=User.ROLE_COACH).order_by('username')
        query = self.request.GET.get('q', '').strip()
        if query:
            qs = qs.filter(
                Q(specialties__icontains=query)
                | Q(username__icontains=query)
                | Q(bio__icontains=query)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['query'] = self.request.GET.get('q', '')
        my_requests = {
            r.coach_id: r for r in CoachRequest.objects.filter(athlete=self.request.user)
        }
        coaches = list(ctx['coaches'])
        for coach in coaches:
            coach.my_request = my_requests.get(coach.id)

        # Pin the athlete's current coach (or the coach they have a pending
        # request with) to the top of the list, since that's the one action
        # they're most likely to want (remove / cancel).
        def sort_key(coach):
            if coach.id == self.request.user.coach_id:
                priority = 0
            elif coach.my_request and coach.my_request.status == CoachRequest.STATUS_PENDING:
                priority = 1
            else:
                priority = 2
            return (priority, coach.username.lower())

        coaches.sort(key=sort_key)
        ctx['coaches'] = coaches

        # An athlete can only have one coach, and one pending request, at a
        # time - used by the template to explain why the "send request"
        # button is hidden for other coaches.
        ctx['user_has_coach'] = self.request.user.coach_id is not None
        ctx['pending_request'] = CoachRequest.objects.filter(
            athlete=self.request.user, status=CoachRequest.STATUS_PENDING
        ).select_related('coach').first()
        return ctx


class CoachRequestCreateView(LoginRequiredMixin, StandardUserRequiredMixin, View):
    """Sends a coaching request from the current athlete to a chosen coach.

    An athlete can have at most one coach, and at most one pending request,
    at a time: this avoids the ambiguous situation where two coaches accept
    two different requests from the same athlete and silently overwrite
    each other."""

    def post(self, request, coach_id):
        coach = get_object_or_404(User, pk=coach_id, role=User.ROLE_COACH)

        if request.user.coach_id is not None:
            messages.error(
                request,
                'You already have a coach. Remove your current coach before requesting a new one.',
            )
            return redirect('accounts:coach-list')

        existing_pending = CoachRequest.objects.filter(
            athlete=request.user, status=CoachRequest.STATUS_PENDING
        ).exclude(coach=coach).first()
        if existing_pending:
            messages.error(
                request,
                f'You already have a pending request to {existing_pending.coach.username}. '
                'Withdraw it before requesting a different coach.',
            )
            return redirect('accounts:coach-list')

        if CoachRequest.objects.filter(
            athlete=request.user, coach=coach, status=CoachRequest.STATUS_PENDING
        ).exists():
            messages.info(request, f'You already have a pending request to {coach.username}.')
            return redirect('accounts:coach-list')

        form = CoachRequestForm(request.POST)
        message = form.data.get('message', '').strip() if form.is_valid() else ''
        CoachRequest.objects.create(athlete=request.user, coach=coach, message=message)
        messages.success(request, f'Request sent to {coach.username}.')
        return redirect('accounts:coach-list')


class CoachRequestWithdrawView(LoginRequiredMixin, StandardUserRequiredMixin, View):
    """Lets an athlete cancel a request they sent, as long as it's still
    pending. Shows a confirmation page first, matching the delete flow used
    for workouts/goals/progress entries."""

    template_name = 'accounts/coach_request_withdraw_confirm.html'

    def get_object(self, request, pk):
        return get_object_or_404(CoachRequest, pk=pk, athlete=request.user)

    def get(self, request, pk):
        coach_request = self.get_object(request, pk)
        if coach_request.status != CoachRequest.STATUS_PENDING:
            messages.error(request, 'Only pending requests can be withdrawn.')
            return redirect('accounts:coach-list')
        return render(request, self.template_name, {'coach_request': coach_request})

    def post(self, request, pk):
        coach_request = self.get_object(request, pk)
        if coach_request.status != CoachRequest.STATUS_PENDING:
            messages.error(request, 'Only pending requests can be withdrawn.')
        else:
            coach_request.delete()
            messages.success(request, 'Request withdrawn.')
        return redirect('accounts:coach-list')


class CoachRequestInboxView(LoginRequiredMixin, CoachOnlyMixin, ListView):
    """Requests a coach has received from athletes wanting to be coached."""

    model = CoachRequest
    template_name = 'accounts/coach_request_inbox.html'
    context_object_name = 'requests'

    def get_queryset(self):
        return CoachRequest.objects.filter(coach=self.request.user)


class CoachRequestRespondView(LoginRequiredMixin, CoachOnlyMixin, View):
    """Lets a coach accept or decline a pending request. Accepting assigns
    the athlete's ``coach`` field, exactly like an admin would in the admin
    panel, but through a self-service workflow."""

    def post(self, request, pk, action):
        coach_request = get_object_or_404(CoachRequest, pk=pk, coach=request.user)

        if coach_request.status != CoachRequest.STATUS_PENDING:
            messages.error(request, 'This request has already been handled.')
            return redirect('accounts:coach-request-inbox')

        if action == 'accept':
            coach_request.status = CoachRequest.STATUS_ACCEPTED
            coach_request.responded_at = timezone.now()
            coach_request.save(update_fields=['status', 'responded_at'])
            athlete = coach_request.athlete
            athlete.coach = request.user
            athlete.save(update_fields=['coach'])
            messages.success(request, f'You are now coaching {athlete.username}.')
        elif action == 'decline':
            coach_request.status = CoachRequest.STATUS_DECLINED
            coach_request.responded_at = timezone.now()
            coach_request.save(update_fields=['status', 'responded_at'])
            messages.warning(request, f'Request from {coach_request.athlete.username} declined.')
        else:
            messages.error(request, 'Invalid action.')
        return redirect('accounts:coach-request-inbox')


class RemoveAthleteView(LoginRequiredMixin, CoachOnlyMixin, View):
    """Lets a coach unassign one of their athletes. The athlete keeps all
    their own data (workouts, goals, progress); only the coach link is
    removed, and they can request a coach again at any time. Shows a
    confirmation page first, matching the delete flow used for
    workouts/goals/progress entries."""

    template_name = 'accounts/remove_athlete_confirm.html'

    def get_object(self, request, athlete_id):
        return get_object_or_404(request.user.assigned_users, pk=athlete_id)

    def get(self, request, athlete_id):
        athlete = self.get_object(request, athlete_id)
        return render(request, self.template_name, {'athlete': athlete})

    def post(self, request, athlete_id):
        athlete = self.get_object(request, athlete_id)
        athlete.coach = None
        athlete.save(update_fields=['coach'])
        messages.success(request, f'{athlete.username} is no longer one of your athletes.')
        return redirect('workouts:coach-dashboard')


class RemoveCoachView(LoginRequiredMixin, StandardUserRequiredMixin, View):
    """Lets an athlete remove their currently assigned coach. Shows a
    confirmation page first, matching the delete flow used for
    workouts/goals/progress entries."""

    template_name = 'accounts/remove_coach_confirm.html'

    def get(self, request):
        if request.user.coach_id is None:
            messages.info(request, 'You do not currently have a coach.')
            return redirect('accounts:coach-list')
        return render(request, self.template_name, {'coach': request.user.coach})

    def post(self, request):
        if request.user.coach_id is None:
            messages.info(request, 'You do not currently have a coach.')
        else:
            coach_name = request.user.coach.username
            request.user.coach = None
            request.user.save(update_fields=['coach'])
            messages.success(request, f'You are no longer coached by {coach_name}.')
        return redirect('accounts:coach-list')
