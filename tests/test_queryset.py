import unittest
from unittest.mock import patch, MagicMock
from django_firebase_orm.models import Model, initialize_firebase
from django_firebase_orm.queryset import QuerySet

class User(Model):
    name = ''
    age = 0

class TestQuerySet(unittest.TestCase):
    @patch('django_firebase_orm.models.firestore')
    @patch('django_firebase_orm.models.firebase_admin')
    def setUp(self, mock_firebase_admin, mock_firestore):
        self.mock_firestore = mock_firestore
        self.mock_firebase_admin = mock_firebase_admin
        self.mock_db = MagicMock()
        self.mock_firestore.client.return_value = self.mock_db
        self.mock_collection = MagicMock()
        self.mock_db.collection.return_value = self.mock_collection
        from django_firebase_orm import models
        models._firebase_app = None
        models._db = None
        initialize_firebase()

    def test_queryset_all(self):
        doc = MagicMock()
        doc.id = '1'
        doc.to_dict.return_value = {'name': 'A', 'age': 10}
        self.mock_collection.stream.return_value = [doc]
        qs = QuerySet(User)
        users = qs.all()
        self.assertEqual(len(users), 1)
        self.assertEqual(users[0].name, 'A')

    def test_queryset_get(self):
        doc = MagicMock()
        doc.exists = True
        doc.id = '1'
        doc.to_dict.return_value = {'name': 'A', 'age': 10}
        self.mock_collection.document().get.return_value = doc
        qs = QuerySet(User)
        user = qs.get('1')
        self.assertIsInstance(user, User)
        self.assertEqual(user.name, 'A')

    def test_queryset_filter_execute(self):
        doc = MagicMock()
        doc.id = '1'
        doc.to_dict.return_value = {'name': 'A', 'age': 10}
        # Mock chained where().stream()
        mock_query = MagicMock()
        mock_query.stream.return_value = [doc]
        self.mock_collection.where.return_value = mock_query
        qs = QuerySet(User).filter(name='A')
        users = qs.execute()
        self.mock_collection.where.assert_called_with('name', '==', 'A')
        self.assertEqual(len(users), 1)
        self.assertEqual(users[0].name, 'A')

    def test_queryset_update(self):
        doc = MagicMock()
        doc.id = '1'
        doc.to_dict.return_value = {'name': 'A', 'age': 10}
        mock_query = MagicMock()
        mock_query.stream.return_value = [doc]
        self.mock_collection.where.return_value = mock_query
        qs = QuerySet(User).filter(name='A')
        count = qs.update(age=11)
        self.mock_collection.document.assert_called_with('1')
        self.mock_collection.document().update.assert_called_once_with({'age': 11})
        self.assertEqual(count, 1)

    def test_queryset_delete(self):
        doc = MagicMock()
        doc.id = '1'
        doc.to_dict.return_value = {'name': 'A', 'age': 10}
        mock_query = MagicMock()
        mock_query.stream.return_value = [doc]
        self.mock_collection.where.return_value = mock_query
        qs = QuerySet(User).filter(name='A')
        count = qs.delete()
        self.mock_collection.document.assert_called_with('1')
        self.mock_collection.document().delete.assert_called_once()
        self.assertEqual(count, 1)

if __name__ == '__main__':
    unittest.main()
