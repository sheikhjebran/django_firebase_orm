from django.apps import AppConfig


class DjangoFirebaseOrmConfig(AppConfig):
	name = 'django_firebase_orm'
	verbose_name = 'Django Firebase ORM'

	def ready(self):
		from django.conf import settings
		from .models import initialize_firebase

		if not getattr(settings, 'FIREBASE_AUTO_INIT', False):
			return

		initialize_firebase()