# Fitness Tracker

**Student:** Pietro Pinzani
**Course:** Back-end PPM 2026
**Project type:** Full-Stack Web Application
**Track:** 5 - Fitness Tracking Application
**Framework:** Django (server-rendered templates, no DRF)

## Description

Fitness Tracker is a small web application that lets people log their workouts, set
fitness goals, and track body-weight progress over time. Coaches can be assigned to
users and follow their training, leaving feedback directly on individual workouts.

## Implemented features (by role)

### Standard user
- Register a new account and log in / log out.
- View a personal dashboard with quick stats (total workouts, active goals, latest weight).
- Full CRUD (create, read, update, delete) on **workouts** (type, date, duration, calories, notes).
- Create, edit and delete **goals**, with a status (active / achieved / abandoned), including quick
  "mark as achieved / abandoned" actions.
- Add **progress entries** (weight, body fat %) and see them plotted on a line chart.
- Edit their own profile (bio, height, date of birth, and an optional profile picture -
  falls back to a colored initial avatar if none is uploaded).
- Read feedback left by their coach on individual workouts.
- **Search for a coach** by specialty, username or bio, and **send a coaching request** with an
  optional message. The current/pending coach and the option to remove or cancel the
  request live directly on the **"Find a Coach"** page.

### Coach
- Dedicated **"My Athletes"** dashboard listing every user assigned to them, and can
  **add a goal directly to one of their athletes**.
- A full **athlete profile page** for each assigned athlete: complete workout history,
  all goals, and a weight/body-fat progress chart.
- Can **edit or delete** the goals they've created for their athletes.
- Read-only access to the workouts of their assigned athletes (cannot edit or delete them).
- Leave feedback comments on an athlete's workout.
- A dedicated **"Requests" inbox** listing coaching requests received from athletes, with
  **Accept / Decline** actions. Accepting a request assigns that athlete to the coach.

### Administrator (superuser)
- Full access to the Django admin panel to manage users, roles, coach assignments,
  workouts, goals, progress entries and feedback.

## Technical requirements checklist

- 2 Django apps: `accounts` (custom user model, auth, profile) and `workouts`
  (workouts, goals, progress entries, coach feedback).
- Relational model: `Workout.user`, `Goal.user`, `ProgressEntry.user` and
  `CoachFeedback.workout` / `CoachFeedback.coach` are all foreign keys; `User.coach`
  is a self-referential foreign key linking athletes to their coach; `CoachRequest.athlete`
  / `CoachRequest.coach` model the self-service coach search and request workflow.
- Custom user model (`accounts.User`, extends `AbstractUser`) with a `role` field
  (`user` / `coach`).
- 2 roles with different permissions enforced in the views (not just in templates):
  standard users only see/edit their own data; coaches only see assigned athletes and
  cannot edit their workouts, only add feedback.
- Class-based views throughout (`ListView`, `CreateView`, `UpdateView`, `DeleteView`,
  `DetailView`, `TemplateView`).
- Form validation with `ModelForm` and custom `clean_*` methods (e.g. workout duration,
  realistic weight range) with user-friendly error messages.
- Full CRUD on the main resource (`Workout`).
- Django migrations are included and consistent with the models (`accounts/migrations/`,
  `workouts/migrations/`) - the project can be recreated from an empty database with
  `migrate` + `seed_demo_data`.
- Pre-populated SQLite database with demo accounts and realistic data (see below).

## Project structure

```
fitness-tracker/
├── accounts/          # custom user model, registration, login, profile
├── workouts/          # workouts, goals, progress entries, coach feedback
├── templates/          # base template shared by all pages
├── static/             # CSS
├── fitness_tracker/    # project settings, urls, wsgi/asgi
├── db.sqlite3          # pre-populated demo database
├── requirements.txt
└── manage.py
```

## Local installation instructions

1. Clone the repository:
   ```bash
   git clone <YOUR_REPOSITORY_URL>
   cd fitness-tracker
   ```
2. Create and activate a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate        # on Windows: venv\Scripts\activate
   ```
3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Apply migrations (the repository already ships a populated `db.sqlite3`, this
   step is only needed if you want to rebuild the database from scratch):
   ```bash
   python manage.py migrate
   python manage.py seed_demo_data
   ```
5. Start the development server:
   ```bash
   python manage.py runserver
   ```
6. Open http://127.0.0.1:8000 in your browser.

## Database

The repository includes `db.sqlite3`, already populated with demo accounts and
realistic workouts, goals and progress entries for two demo users, generated with
the custom management command `python manage.py seed_demo_data`.

## Demo accounts

| Username     | Password     | Role                     |
|--------------|--------------|--------------------------|
| admin_demo   | admin12345   | Administrator (superuser)|
| coach_demo   | coach12345   | Coach                    |
| coach2_demo  | coach12345   | Coach                    |
| coach3_demo  | coach12345   | Coach                    |
| coach4_demo  | coach12345   | Coach                    |
| coach5_demo  | coach12345   | Coach                    |
| user_demo    | user12345    | Standard user            |
| user2_demo   | user12345    | Standard user            |
| user3_demo   | user12345    | Standard user (no coach yet)|

`user_demo` and `user2_demo` are both assigned to `coach_demo`. `user3_demo` has no coach yet and
already has one pending request to `coach2_demo` and one declined request from `coach_demo` — log in
as `user3_demo` to test sending new requests, or as `coach2_demo` to test accepting/declining them.

## Online deployment

Deployed on Render (free tier): `<TODO: add your deployment URL here after deploying>`

## Browser-based testing scenario

1. Log in as `user_demo` / `user12345`.
2. Go to **Workouts** → **Log a workout**, fill in the form and save: it appears in the list.
3. Edit the workout you just created, change the duration, save, and verify the change.
4. Go to **Goals** → **Add a goal**, then **Progress** → **Add entry**: check the weight chart updates.
5. Log out and log in as `coach_demo` / `coach12345`.
6. Go to **My athletes**, open one of `user_demo`'s workouts and leave a feedback comment.
7. Log back in as `user_demo` and confirm the feedback is visible on that workout.
8. Try to open another user's workout URL directly as `user_demo` (e.g. change the
   workout id in the address bar to one owned by `user2_demo`) and verify access is
   denied / redirected — this demonstrates permission enforcement.
9. Log in as `user3_demo` / `user12345`, go to **Find a Coach**, search for "strength",
   and send a request to a coach.
10. Log in as `coach2_demo` / `coach12345`, go to **Requests**, and accept the pending
    request from `user3_demo` — verify `user3_demo` now appears under "My Athletes".
11. As `coach_demo`, open `user_demo`'s full profile from "My Athletes" (workout history,
    goals, and progress chart), then edit one of the goals you see there and verify the change.
12. As `user_demo`, go to **Find a Coach** and try to remove your current coach: you'll land
    on a confirmation page first (not an instant action) before the change is applied.

## Notes

- Passwords above are demo credentials created only for evaluation purposes, as
  required by the assignment; they are not real personal credentials.
- `DEBUG` and `ALLOWED_HOSTS` are controlled through the `DJANGO_DEBUG` and
  `DJANGO_ALLOWED_HOSTS` environment variables so the same code base can run
  locally and in production.
