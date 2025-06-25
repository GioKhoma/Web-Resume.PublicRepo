# Run Django commands inside the container
run:
	docker compose -f docker-compose.local.yml run --rm django python manage.py runserver 0.0.0.0:8000

migrate:
	docker compose -f docker-compose.local.yml run --rm django python manage.py migrate

makemigrations:
	docker compose -f docker-compose.local.yml run --rm django python manage.py makemigrations

createsuperuser:
	docker compose -f docker-compose.local.yml run --rm django python manage.py createsuperuser

shell:
	docker compose -f docker-compose.local.yml run --rm django python manage.py shell

collectstatic:
	docker compose -f docker-compose.local.yml run --rm django python manage.py collectstatic --noinput
