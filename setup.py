from setuptools import setup, find_packages

setup(
    name='django_firebase_orm',
    version='0.1.0',
    description='Django ORM-like interface for Firebase',
    author='Jebran Sheikh',
    author_email='sheikhjebran@gmail.com',
    packages=find_packages(),
    install_requires=[
        'Django>=4.2',
        'firebase-admin',
    ],
    python_requires='>=3.11',
)