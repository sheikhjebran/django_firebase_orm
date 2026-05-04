# django_firebase_orm

A Django ORM-like interface for Firebase.

## Features
- Define models similar to Django ORM
- Query and manage data in Firebase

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
