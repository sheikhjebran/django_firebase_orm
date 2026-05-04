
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

	def execute(self):
		# Only supports simple AND filters for now
		query = self.model.collection()
		for f in self._filters:
			for k, v in f.items():
				query = query.where(k, '==', v)
		docs = query.stream()
		return [self.model(id=doc.id, **doc.to_dict()) for doc in docs]
