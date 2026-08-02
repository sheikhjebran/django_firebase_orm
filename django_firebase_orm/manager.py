
from .queryset import QuerySet

class Manager:
	def __init__(self, model):
		self.model = model

	def all(self):
		return QuerySet(self.model).all()

	def filter(self, **kwargs):
		return QuerySet(self.model).filter(**kwargs).execute()

	def get(self, id):
		return QuerySet(self.model).get(id)

	def update(self, **kwargs):
		return QuerySet(self.model).update(**kwargs)

	def delete(self):
		return QuerySet(self.model).delete()
