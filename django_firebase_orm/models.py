
import firebase_admin
from firebase_admin import credentials, firestore

_firebase_app = None
_db = None

def initialize_firebase(cred_path=None):
	global _firebase_app, _db
	if not _firebase_app:
		if cred_path:
			cred = credentials.Certificate(cred_path)
			_firebase_app = firebase_admin.initialize_app(cred)
		else:
			_firebase_app = firebase_admin.initialize_app()
		_db = firestore.client()

class ModelMeta(type):
	def __new__(cls, name, bases, attrs):
		fields = {
			k: v
			for k, v in attrs.items()
			if not k.startswith('__') and not k.startswith('_') and k != 'id' and not callable(v)
		}
		attrs['_fields'] = fields
		return super().__new__(cls, name, bases, attrs)

class Model(metaclass=ModelMeta):
	id = None

	def __init__(self, **kwargs):
		for field in self._fields:
			setattr(self, field, kwargs.get(field))
		self.id = kwargs.get('id')

	@classmethod
	def collection(cls):
		if _db is None:
			raise RuntimeError('Firebase not initialized. Call initialize_firebase().')
		return _db.collection(cls.__name__.lower())

	def save(self):
		data = {field: getattr(self, field) for field in self._fields}
		if self.id:
			self.collection().document(self.id).set(data)
		else:
			doc_ref = self.collection().add(data)[1]
			self.id = doc_ref.id
		return self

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
	def get(cls, id):
		doc = cls.collection().document(id).get()
		if doc.exists:
			return cls(id=doc.id, **doc.to_dict())
		return None

	@classmethod
	def all(cls):
		docs = cls.collection().stream()
		return [cls(id=doc.id, **doc.to_dict()) for doc in docs]
