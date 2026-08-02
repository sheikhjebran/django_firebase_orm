
from typing import Any, Dict, List, Optional, TypeVar
from .queryset import QuerySet

T = TypeVar('T')


class Manager:
	"""Manager class to access model query methods."""

	def __init__(self, model: Any) -> None:
		self.model = model

	def all(self) -> List[T]:
		"""Return all model instances from the collection."""
		return QuerySet(self.model).all()

	def filter(self, **kwargs: Any) -> List[T]:
		"""Return filtered model instances using equality conditions."""
		return QuerySet(self.model).filter(**kwargs).execute()

	def get(self, id: str) -> Optional[T]:
		"""Return a single model instance by document ID."""
		return QuerySet(self.model).get(id)

	def update(self, **kwargs):
		return QuerySet(self.model).update(**kwargs)

	def delete(self):
		return QuerySet(self.model).delete()
