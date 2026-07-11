import random
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import CoachRequest
from workouts.models import CoachFeedback, Goal, ProgressEntry, Workout

User = get_user_model()

WORKOUT_TYPES = ['cardio', 'strength', 'flexibility', 'sport', 'other']


class Command(BaseCommand):
    help = 'Populate the database with demo accounts and realistic fitness data.'

    def handle(self, *args, **options):
        self.stdout.write('Seeding demo data...')

        # --- Superuser / administrator -------------------------------------------------
        admin, _ = User.objects.get_or_create(
            username='admin_demo',
            defaults={'email': 'admin_demo@example.com'},
        )
        admin.role = User.ROLE_USER
        admin.is_staff = True
        admin.is_superuser = True
        admin.set_password('admin12345')
        admin.save()

        # --- Coaches ------------------------------------------------------------------------
        coach, _ = User.objects.get_or_create(
            username='coach_demo',
            defaults={'email': 'coach_demo@example.com'},
        )
        coach.role = User.ROLE_COACH
        coach.bio = 'Certified personal trainer with 8 years of experience.'
        coach.specialties = 'running, weight loss, cardio'
        coach.set_password('coach12345')
        coach.save()

        coach2, _ = User.objects.get_or_create(
            username='coach2_demo',
            defaults={'email': 'coach2_demo@example.com'},
        )
        coach2.role = User.ROLE_COACH
        coach2.bio = 'Strength and conditioning specialist, former powerlifter.'
        coach2.specialties = 'strength training, powerlifting, muscle gain'
        coach2.set_password('coach12345')
        coach2.save()

        coach3, _ = User.objects.get_or_create(
            username='coach3_demo',
            defaults={'email': 'coach3_demo@example.com'},
        )
        coach3.role = User.ROLE_COACH
        coach3.bio = 'Certified yoga and mobility instructor focused on injury prevention.'
        coach3.specialties = 'yoga, flexibility, mobility, recovery'
        coach3.set_password('coach12345')
        coach3.save()

        coach4, _ = User.objects.get_or_create(
            username='coach4_demo',
            defaults={'email': 'coach4_demo@example.com'},
        )
        coach4.role = User.ROLE_COACH
        coach4.bio = 'Former marathon runner, now coaching endurance and triathlon athletes.'
        coach4.specialties = 'running, marathon, triathlon, endurance'
        coach4.set_password('coach12345')
        coach4.save()

        coach5, _ = User.objects.get_or_create(
            username='coach5_demo',
            defaults={'email': 'coach5_demo@example.com'},
        )
        coach5.role = User.ROLE_COACH
        coach5.bio = 'Nutrition-focused trainer helping clients with sustainable weight loss.'
        coach5.specialties = 'weight loss, nutrition, general fitness'
        coach5.set_password('coach12345')
        coach5.save()

        # --- Standard users -----------------------------------------------------------
        user1, _ = User.objects.get_or_create(
            username='user_demo',
            defaults={'email': 'user_demo@example.com'},
        )
        user1.role = User.ROLE_USER
        user1.coach = coach
        user1.height_cm = 178
        user1.set_password('user12345')
        user1.save()

        user2, _ = User.objects.get_or_create(
            username='user2_demo',
            defaults={'email': 'user2_demo@example.com'},
        )
        user2.role = User.ROLE_USER
        user2.coach = coach
        user2.height_cm = 165
        user2.set_password('user12345')
        user2.save()

        # A third standard user with no coach yet, so the "find a coach and
        # send a request" workflow can be tested from a clean state.
        user3, _ = User.objects.get_or_create(
            username='user3_demo',
            defaults={'email': 'user3_demo@example.com'},
        )
        user3.role = User.ROLE_USER
        user3.coach = None
        user3.height_cm = 172
        user3.set_password('user12345')
        user3.save()

        today = timezone.localdate()

        for user, start_weight in [(user1, 82.5), (user2, 63.0)]:
            Workout.objects.filter(user=user).delete()
            Goal.objects.filter(user=user).delete()
            ProgressEntry.objects.filter(user=user).delete()

            for i in range(12):
                Workout.objects.create(
                    user=user,
                    workout_type=random.choice(WORKOUT_TYPES),
                    date=today - timedelta(days=i * 3),
                    duration_minutes=random.choice([20, 30, 45, 60]),
                    calories_burned=random.randint(150, 600),
                    notes='Demo workout session.',
                )

            Goal.objects.create(
                user=user, title='Run 5k without stopping',
                description='Build up endurance gradually with weekly runs.',
                target_date=today + timedelta(days=30), status='active',
            )
            Goal.objects.create(
                user=user, title='Lose 3kg',
                description='Combine cardio sessions with a balanced diet.',
                target_date=today + timedelta(days=60), status='active',
            )
            Goal.objects.create(
                user=user, title='Complete first month of training',
                description='Stay consistent with at least 3 sessions per week.',
                target_date=today - timedelta(days=5), status='achieved',
            )

            weight = start_weight
            for i in range(8):
                weight -= random.uniform(0, 0.4)
                ProgressEntry.objects.create(
                    user=user,
                    date=today - timedelta(days=(8 - i) * 7),
                    weight_kg=round(weight, 1),
                    body_fat_percent=round(random.uniform(15, 25), 1),
                    notes='',
                )

        # user3 has no coach yet, so give them a lighter history: fewer
        # workouts and just a couple of progress entries.
        Workout.objects.filter(user=user3).delete()
        ProgressEntry.objects.filter(user=user3).delete()

        for i in range(4):
            Workout.objects.create(
                user=user3,
                workout_type=random.choice(WORKOUT_TYPES),
                date=today - timedelta(days=i * 5),
                duration_minutes=random.choice([20, 30, 45]),
                calories_burned=random.randint(150, 500),
                notes='Demo workout session.',
            )

        weight = 70.0
        for i in range(3):
            weight -= random.uniform(0, 0.3)
            ProgressEntry.objects.create(
                user=user3,
                date=today - timedelta(days=(3 - i) * 7),
                weight_kg=round(weight, 1),
                body_fat_percent=round(random.uniform(15, 25), 1),
                notes='',
            )

        # --- Coach feedback on one recent workout per user -----------------------------
        for user in [user1, user2]:
            workout = Workout.objects.filter(user=user).order_by('-date').first()
            if workout:
                CoachFeedback.objects.get_or_create(
                    coach=coach, workout=workout,
                    defaults={'comment': 'Great job, keep the intensity up next time!'},
                )

        # --- Sample coaching requests, so both the athlete and coach inboxes
        # already have something to show -----------------------------------------------
        CoachRequest.objects.get_or_create(
            athlete=user3, coach=coach2,
            defaults={
                'message': 'Hi! I would like to focus on strength training, could you coach me?',
                'status': CoachRequest.STATUS_PENDING,
            },
        )
        CoachRequest.objects.get_or_create(
            athlete=user3, coach=coach,
            defaults={
                'message': 'Looking for help with running form.',
                'status': CoachRequest.STATUS_DECLINED,
            },
        )

        self.stdout.write(self.style.SUCCESS('Demo data created successfully.'))
        self.stdout.write(
            'Accounts: admin_demo/admin12345, coach_demo/coach12345, coach2_demo/coach12345, '
            'coach3_demo/coach12345, coach4_demo/coach12345, coach5_demo/coach12345, '
            'user_demo/user12345, user2_demo/user12345, user3_demo/user12345'
        )
