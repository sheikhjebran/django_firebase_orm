# django_firebase_orm

A Firestore-backed, Django-project-friendly model layer.

This repository currently provides a small ORM-like wrapper around Firebase
Admin + Cloud Firestore. It is useful inside a Django project, but it is not yet
a drop-in replacement for `django.db.models`.

## Features
- Define models similar to Django ORM
- Query and manage data in Firebase

## Current Scope
- Model definition and basic persistence
- `save`, `update`, `delete`, `get`, `all`, and simple equality filters
- Bulk queryset and manager `update`/`delete` helpers
- Service-account based Firebase initialization

## Current Limitations
- No Django model inheritance or migrations
- No field validation, relations, or model managers integrated with Django
- Query support is limited to simple Firestore `where(... == ...)` filtering
- Collection names map to the lowercase model class name

## Recommended Next Steps
1. Add explicit field types and validation.
2. Add `update` and `delete` helpers.
3. Support Django settings-based initialization.
4. Add relation support or document Firestore subcollection patterns.
5. Decide whether this project should stay an ORM-like wrapper or become a full Django app integration.

## Installation
```bash
pip install firebase-admin
```


## Usage
```python
from django_firebase_orm import Model, Manager, initialize_firebase

# Initialize Firebase (provide path to your service account key if needed)
initialize_firebase('path/to/serviceAccountKey.json')

class User(Model):
    name = ''
    age = 0

# Create a user
user = User(name='Alice', age=30)
user.save()

# Query users
users = User.all()
user = User.get('some_id')

# Using Manager
manager = Manager(User)
users_named_alice = manager.filter(name='Alice')
```

## Running Tests
To run the unit tests:
```bash
python -m unittest discover -s tests
```

## License
MIT
