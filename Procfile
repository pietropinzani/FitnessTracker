web: python manage.py collectstatic --no-input --clear && python manage.py migrate && gunicorn fitness_tracker.wsgi:application --bind 0.0.0.0:$PORT
