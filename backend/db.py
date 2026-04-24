import json
from copy import deepcopy
from pathlib import Path
from threading import RLock


DATA_FILE = Path(__file__).resolve().parent.parent / "database" / "data.json"


class _JsonResult:
	def __init__(self, modified_count: int = 0):
		self.modified_count = modified_count


class JsonCollection:
	def __init__(self, store, key: str):
		self._store = store
		self._key = key

	def find_one(self, query, projection=None):
		for document in self._store.read().get(self._key, []):
			if self._matches(document, query):
				return self._project(document, projection)
		return None

	def find(self, query, projection=None):
		results = []
		for document in self._store.read().get(self._key, []):
			if self._matches(document, query):
				results.append(self._project(document, projection))
		return results

	def insert_one(self, document):
		self._store.mutate(self._key, lambda items: items.append(deepcopy(document)))
		return _JsonResult(1)

	def insert_many(self, documents):
		documents = list(documents)
		self._store.mutate(self._key, lambda items: items.extend(deepcopy(documents)))
		return _JsonResult(len(documents))

	def delete_many(self, query):
		modified_count = 0

		def mutate(items):
			nonlocal modified_count
			remaining = []
			for document in items:
				if self._matches(document, query):
					modified_count += 1
				else:
					remaining.append(document)
			items[:] = remaining

		self._store.mutate(self._key, mutate)
		return _JsonResult(modified_count)

	def update_one(self, query, update):
		modified_count = 0

		def mutate(items):
			nonlocal modified_count
			for document in items:
				if self._matches(document, query):
					self._apply_update(document, update)
					modified_count = 1
					break

		self._store.mutate(self._key, mutate)
		return _JsonResult(modified_count)

	@staticmethod
	def _matches(document, query):
		return all(document.get(field) == value for field, value in query.items())

	@staticmethod
	def _project(document, projection):
		result = deepcopy(document)
		if projection and projection.get("_id") == 0:
			result.pop("_id", None)
		return result

	@staticmethod
	def _apply_update(document, update):
		for operator, payload in update.items():
			if operator == "$inc":
				for field, value in payload.items():
					document[field] = document.get(field, 0) + value
			elif operator == "$set":
				for field, value in payload.items():
					document[field] = value


class JsonStore:
	def __init__(self, file_path: Path):
		self.file_path = file_path
		self.lock = RLock()
		self.file_path.parent.mkdir(parents=True, exist_ok=True)
		self._ensure_structure()

	def read(self):
		with self.lock:
			return self._read_unlocked()

	def mutate(self, key, callback):
		with self.lock:
			data = self._read_unlocked()
			callback(data[key])
			self._write(data)

	def _ensure_structure(self):
		if not self.file_path.exists():
			self._write({"users": [], "trains": [], "bookings": []})
			return

		raw_data = self._read_unlocked()

		data = self._normalize(raw_data)
		if data != raw_data:
			self._write(data)

	def _read_unlocked(self):
		with self.file_path.open("r", encoding="utf-8") as handle:
			data = json.load(handle)
		return self._normalize(data)

	def _normalize(self, data):
		if "trains" in data and "users" not in data and "bookings" not in data:
			data = {
				"users": [],
				"trains": data.get("trains", []),
				"bookings": [],
			}
		else:
			data = {
				"users": data.get("users", []),
				"trains": data.get("trains", []),
				"bookings": data.get("bookings", []),
			}

		return data

	def _write(self, data):
		with self.file_path.open("w", encoding="utf-8") as handle:
			json.dump(data, handle, indent=4)


store = JsonStore(DATA_FILE)

users_collection = JsonCollection(store, "users")
trains_collection = JsonCollection(store, "trains")
bookings_collection = JsonCollection(store, "bookings")