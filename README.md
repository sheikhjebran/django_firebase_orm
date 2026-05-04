# django_firebase_orm

A Django ORM-like interface for Firebase Firestore.

## Features
- Define simple model classes like Django ORM
- Save, retrieve, and query Firestore documents
- Manager and QuerySet wrapper for common query patterns

## Installation
```bash
pip install -r requirements.txt
```

## Usage
```python
from django_firebase_orm import Model, Manager, initialize_firebase

initialize_firebase('path/to/serviceAccountKey.json')

class User(Model):
    name = ''
    age = 0

# Create a user
user = User(name='Alice', age=30)
user.save()

# Query a single user
user = User.get('some_id')

# Query all users
users = User.all()

# Use Manager filtering
manager = Manager(User)
alice_users = manager.filter(name='Alice')
```

## Advanced Usage
```python
class Post(Model):
    title = ''
    content = ''
    published = False

# Filter by field equality
posts = Manager(Post).filter(published=True)

# Update an existing record
post = Post.get('document-id')
if post:
    post.title = 'Updated title'
    post.save()
```

## Development
```bash
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests
```

## Project Structure
- `django_firebase_orm/` — package source
- `tests/` — unit tests
- `setup.py` — package metadata
- `requirements.txt` — runtime dependencies
- `requirements-dev.txt` — development dependencies

## License
MIT
