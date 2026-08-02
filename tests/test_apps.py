import sys
import types
import unittest
from unittest.mock import MagicMock, patch


class TestDjangoFirebaseOrmConfig(unittest.TestCase):
	def setUp(self):
		self.original_modules = {}
		for module_name in ('django', 'django.apps', 'django.conf'):
			if module_name in sys.modules:
				self.original_modules[module_name] = sys.modules[module_name]

		fake_django = types.ModuleType('django')
		fake_apps = types.ModuleType('django.apps')
		fake_conf = types.ModuleType('django.conf')

		class FakeAppConfig:
			def __init__(self, app_name, app_module):
				self.name = app_name
				self.module = app_module

		fake_apps.AppConfig = FakeAppConfig
		fake_conf.settings = types.SimpleNamespace(configured=True, FIREBASE_AUTO_INIT=False)
		fake_django.apps = fake_apps
		fake_django.conf = fake_conf

		sys.modules['django'] = fake_django
		sys.modules['django.apps'] = fake_apps
		sys.modules['django.conf'] = fake_conf

	def tearDown(self):
		for module_name in ('django', 'django.apps', 'django.conf'):
			sys.modules.pop(module_name, None)
		for module_name, module in self.original_modules.items():
			sys.modules[module_name] = module

	@patch('django_firebase_orm.models.initialize_firebase')
	def test_ready_does_not_initialize_by_default(self, mock_initialize_firebase):
		from django_firebase_orm.apps import DjangoFirebaseOrmConfig

		config = DjangoFirebaseOrmConfig('django_firebase_orm', MagicMock())
		config.ready()

		mock_initialize_firebase.assert_not_called()

	@patch('django_firebase_orm.models.initialize_firebase')
	def test_ready_initializes_when_enabled(self, mock_initialize_firebase):
		from django_firebase_orm.apps import DjangoFirebaseOrmConfig
		from django.conf import settings

		settings.FIREBASE_AUTO_INIT = True

		config = DjangoFirebaseOrmConfig('django_firebase_orm', MagicMock())
		config.ready()

		mock_initialize_firebase.assert_called_once_with()