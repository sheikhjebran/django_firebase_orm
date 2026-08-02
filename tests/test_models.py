import unittest
from unittest.mock import patch, MagicMock
from django_firebase_orm.models import Model, initialize_firebase

class User(Model):
    name = ''
    age = 0

class TestModel(unittest.TestCase):
    @patch('django_firebase_orm.models.firestore')
    @patch('django_firebase_orm.models.firebase_admin')
    def setUp(self, mock_firebase_admin, mock_firestore):
        # Patch firebase_admin and firestore for all tests
        self.mock_firestore = mock_firestore
        self.mock_firebase_admin = mock_firebase_admin
        self.mock_db = MagicMock()
        self.mock_firestore.client.return_value = self.mock_db
        self.mock_collection = MagicMock()
        self.mock_db.collection.return_value = self.mock_collection
        # Reset singleton state
        from django_firebase_orm import models
        models._firebase_app = None
        models._db = None
        initialize_firebase()

    def test_model_save_new(self):
        user = User(name='Alice', age=30)
        doc_ref = MagicMock()
        doc_ref.id = 'abc123'
        self.mock_collection.add.return_value = (None, doc_ref)
        user.save()
        self.assertEqual(user.id, 'abc123')
        self.mock_collection.add.assert_called_once()

    def test_model_save_existing(self):
        user = User(name='Bob', age=25, id='xyz789')
        user.save()
        self.mock_collection.document.assert_called_with('xyz789')
        self.mock_collection.document().set.assert_called_once()

    def test_model_save_does_not_persist_id_field(self):
        user = User(name='Alice', age=30, id='abc123')
        user.save()
        payload = self.mock_collection.document().set.call_args[0][0]
        self.assertNotIn('id', payload)
        self.assertEqual(payload, {'name': 'Alice', 'age': 30})

    def test_model_update(self):
        user = User(name='Alice', age=30, id='abc123')
        user.update(age=31)
        self.mock_collection.document.assert_called_with('abc123')
        self.mock_collection.document().update.assert_called_once_with({'age': 31})
        self.assertEqual(user.age, 31)

    def test_model_delete(self):
        user = User(name='Alice', age=30, id='abc123')
        result = user.delete()
        self.mock_collection.document.assert_called_with('abc123')
        self.mock_collection.document().delete.assert_called_once()
        self.assertIsNone(result)

    def test_model_get(self):
        doc = MagicMock()
        doc.exists = True
        doc.id = 'abc123'
        doc.to_dict.return_value = {'name': 'Alice', 'age': 30}
        self.mock_collection.document().get.return_value = doc
        user = User.get('abc123')
        self.assertIsInstance(user, User)
        self.assertEqual(user.name, 'Alice')
        self.assertEqual(user.age, 30)
        self.assertEqual(user.id, 'abc123')

    def test_model_get_not_found(self):
        doc = MagicMock()
        doc.exists = False
        self.mock_collection.document().get.return_value = doc
        user = User.get('notfound')
        self.assertIsNone(user)

    def test_model_all(self):
        doc1 = MagicMock()
        doc1.id = '1'
        doc1.to_dict.return_value = {'name': 'A', 'age': 10}
        doc2 = MagicMock()
        doc2.id = '2'
        doc2.to_dict.return_value = {'name': 'B', 'age': 20}
        self.mock_collection.stream.return_value = [doc1, doc2]
        users = User.all()
        self.assertEqual(len(users), 2)
        self.assertEqual(users[0].name, 'A')
        self.assertEqual(users[1].age, 20)

    def test_initialize_firebase_twice(self):
        # Should not re-initialize
        initialize_firebase()
        self.mock_firebase_admin.initialize_app.assert_called_once()

    @patch('django_firebase_orm.models._get_django_firebase_settings')
    def test_initialize_firebase_from_django_settings(self, mock_get_settings):
        from django_firebase_orm import models

        models._firebase_app = None
        models._db = None
        self.mock_firebase_admin.initialize_app.reset_mock()
        self.mock_firestore.client.reset_mock()
        mock_get_settings.return_value = ('service-account.json', {'projectId': 'demo-project'})

        with patch('django_firebase_orm.models.credentials.Certificate') as mock_certificate, patch(
            'django_firebase_orm.models.firebase_admin.initialize_app'
        ) as mock_initialize_app, patch('django_firebase_orm.models.firestore.client') as mock_firestore_client:
            mock_credential = MagicMock()
            mock_certificate.return_value = mock_credential
            mock_initialize_app.return_value = MagicMock()
            mock_firestore_client.return_value = self.mock_db

            initialize_firebase()

        mock_certificate.assert_called_once_with('service-account.json')
        mock_initialize_app.assert_called_once_with(
            mock_credential,
            options={'projectId': 'demo-project'},
        )
        mock_firestore_client.assert_called_once()

if __name__ == '__main__':
    unittest.main()
