
from typing import Any, Dict, List, Optional, TypeVar

T = TypeVar('T')


class QuerySet:
	"""QuerySet builder for model queries."""

	def __init__(self, model: Any) -> None:
		self.model = model
		self._filters: List[Dict[str, Any]] = []

	def filter(self, **kwargs: Any) -> 'QuerySet':
		"""Add an equality filter to the query.

		Only simple AND filters are supported.
		"""
		self._filters.append(kwargs)
		return self

	def all(self) -> List[T]:
		"""Return all records for the model."""
		return self.model.all()

	def get(self, id: str) -> Optional[T]:
		"""Return a single record by document ID."""
		return self.model.get(id)

	def execute(self) -> List[T]:
		"""Execute the query and return matching model instances."""
		try:
			query = self.model.collection()
			for f in self._filters:
				for k, v in f.items():
					query = query.where(k, '==', v)
			docs = query.stream()
			return [self.model(id=doc.id, **doc.to_dict()) for doc in docs]
		except Exception as e:
			raise RuntimeError(f'Failed to execute query for {self.model.__name__}: {str(e)}')
