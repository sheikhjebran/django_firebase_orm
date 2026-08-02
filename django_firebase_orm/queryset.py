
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

	def _stream(self):
		query = self.model.collection()
		for f in self._filters:
			for k, v in f.items():
				query = query.where(k, '==', v)
		return query.stream()

	def execute(self) -> List[T]:
		"""Execute the query and return matching model instances."""
		docs = self._stream()
		return [self.model(id=doc.id, **doc.to_dict()) for doc in docs]

	def update(self, **kwargs: Any) -> int:
		"""Update all matching documents and return the number modified."""
		docs = self._stream()
		count = 0
		for doc in docs:
			self.model.collection().document(doc.id).update(kwargs)
			count += 1
		return count

	def delete(self) -> int:
		"""Delete all matching documents and return the number removed."""
		docs = self._stream()
		count = 0
		for doc in docs:
			self.model.collection().document(doc.id).delete()
			count += 1
		return count
