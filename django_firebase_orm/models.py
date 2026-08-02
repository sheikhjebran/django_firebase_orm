"""Django ORM-like interface for Firebase models and database initialization."""

from typing import Any, Optional, Dict, List, Type, TypeVar
import firebase_admin
from firebase_admin import credentials, firestore
from os import fspath

_firebase_app = None
_db = None

T = TypeVar('T', bound='Model')


def _get_django_firebase_settings() -> tuple[Optional[str], Optional[Dict[str, Any]]]:
	"""Read Firebase configuration from Django settings if Django is available."""
	try:
		from django.conf import settings as django_settings
	except ImportError:
		return None, None

	if not django_settings.configured:
		return None, None

	return (
		getattr(django_settings, 'FIREBASE_CREDENTIAL_PATH', None),
		getattr(django_settings, 'FIREBASE_OPTIONS', None),
	)


def initialize_firebase(
	cred_path: Optional[str] = None,
	options: Optional[Dict[str, Any]] = None,
) -> None:
	"""
	Initialize Firebase connection.
	
	Args:
		cred_path: Optional path to Firebase service account key JSON file.
			If not provided, uses application default credentials.
		options: Optional Firebase Admin options dictionary.
	
	Raises:
		FileNotFoundError: If cred_path is provided but file doesn't exist.
		ValueError: If Firebase credentials are invalid.
	"""
	global _firebase_app, _db
	if not _firebase_app:
		try:
			settings_cred_path, settings_options = _get_django_firebase_settings()
			resolved_cred_path = cred_path if cred_path is not None else settings_cred_path
			resolved_options = options if options is not None else settings_options

			if resolved_cred_path:
				cred = credentials.Certificate(fspath(resolved_cred_path))
				if resolved_options is not None:
					_firebase_app = firebase_admin.initialize_app(cred, options=resolved_options)
				else:
					_firebase_app = firebase_admin.initialize_app(cred)
			elif resolved_options is not None:
				_firebase_app = firebase_admin.initialize_app(options=resolved_options)
			else:
				_firebase_app = firebase_admin.initialize_app()
			_db = firestore.client()
		except Exception as e:
			raise RuntimeError(f'Failed to initialize Firebase: {str(e)}')


class ModelMeta(type):
	"""Metaclass for Model that extracts field definitions."""

	def __new__(cls, name: str, bases: tuple, attrs: Dict[str, Any]) -> Type:
		"""
		Create a new Model class with field metadata.
		
		Extracts non-callable, non-dunder, non-private attributes as model fields.
		"""
		fields = {
			k: v
			for k, v in attrs.items()
			if not k.startswith('__') and not k.startswith('_') and k != 'id' and not callable(v)
		}
		attrs['_fields'] = fields
		return super().__new__(cls, name, bases, attrs)


class Model(metaclass=ModelMeta):
	"""Base model class for Firebase Firestore documents."""

	id: Optional[str] = None
	_fields: Dict[str, Any] = {}

	def __init__(self, **kwargs: Any) -> None:
		"""
		Initialize a Model instance.
		
		Args:
			**kwargs: Field values and optional 'id' parameter.
		"""
		for field in self._fields:
			setattr(self, field, kwargs.get(field))
		self.id = kwargs.get('id')

	@classmethod
	def collection(cls) -> Any:
		"""
		Get the Firestore collection reference for this model.
		
		Returns:
			Firestore CollectionReference for this model.
		
		Raises:
			RuntimeError: If Firebase has not been initialized.
		"""
		if _db is None:
			raise RuntimeError('Firebase not initialized. Call initialize_firebase().')
		return _db.collection(cls.__name__.lower())

	def save(self) -> 'Model':
		"""
		Save the model instance to Firestore.
		
		Creates a new document if id is None, otherwise updates existing document.
		Sets the id attribute for new documents.
		
		Returns:
			The saved Model instance.
		
		Raises:
			RuntimeError: If Firebase is not initialized.
		"""
		try:
			data = {field: getattr(self, field) for field in self._fields}
			if self.id:
				self.collection().document(self.id).set(data)
			else:
				_, doc_ref = self.collection().add(data)
				self.id = doc_ref.id
			return self
		except Exception as e:
			raise RuntimeError(f'Failed to save {self.__class__.__name__}: {str(e)}')

	def update(self, **kwargs):
		if not self.id:
			raise RuntimeError('Cannot update a document without an id. Call save() first.')

		changes = {}
		for field in self._fields:
			if field in kwargs:
				value = kwargs[field]
				setattr(self, field, value)
				changes[field] = value

		if not changes:
			changes = {field: getattr(self, field) for field in self._fields}

		self.collection().document(self.id).update(changes)
		return self

	def delete(self):
		if not self.id:
			raise RuntimeError('Cannot delete a document without an id. Call save() first.')

		self.collection().document(self.id).delete()
		return None

	@classmethod
	def get(cls: Type[T], id: str) -> Optional[T]:
		"""
		Retrieve a single document by ID.
		
		Args:
			id: The document ID to retrieve.
		
		Returns:
			Model instance if found, None otherwise.
		
		Raises:
			RuntimeError: If Firebase is not initialized.
		"""
		try:
			doc = cls.collection().document(id).get()
			if doc.exists:
				return cls(id=doc.id, **doc.to_dict())
			return None
		except Exception as e:
			raise RuntimeError(f'Failed to get {cls.__name__}: {str(e)}')

	@classmethod
	def all(cls: Type[T]) -> List[T]:
		"""
		Retrieve all documents from the collection.
		
		Returns:
			List of Model instances.
		
		Raises:
			RuntimeError: If Firebase is not initialized.
		"""
		try:
			docs = cls.collection().stream()
			return [cls(id=doc.id, **doc.to_dict()) for doc in docs]
		except Exception as e:
			raise RuntimeError(f'Failed to retrieve all {cls.__name__}: {str(e)}')
