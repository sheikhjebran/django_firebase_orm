
class QuerySet:
	def __init__(self, model):
		self.model = model
		self._filters = []

	def filter(self, **kwargs):
		self._filters.append(kwargs)
		return self

	def all(self):
		return self.model.all()

	def get(self, id):
		return self.model.get(id)

	def _stream(self):
		query = self.model.collection()
		for f in self._filters:
			for k, v in f.items():
				query = query.where(k, '==', v)
		return query.stream()

	def execute(self):
		docs = self._stream()
		return [self.model(id=doc.id, **doc.to_dict()) for doc in docs]

	def update(self, **kwargs):
		docs = self._stream()
		count = 0
		for doc in docs:
			self.model.collection().document(doc.id).update(kwargs)
			count += 1
		return count

	def delete(self):
		docs = self._stream()
		count = 0
		for doc in docs:
			self.model.collection().document(doc.id).delete()
			count += 1
		return count
