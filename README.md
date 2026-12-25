# Product catalogue

A small Django project with products, categories and tags. One page lets you search product descriptions and filter by category and tags, in any combination.

## Setup

Requires Python 3.10 or newer.

```
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata sample_data
python manage.py createsuperuser
python manage.py runserver
```

- Search page: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/

## Tests

```
python manage.py test
```

GitHub Actions runs the same tests on every push.

## Assumptions

- Each product has one category and any number of tags.
- Choosing several tags shows products with any of them by default. A switch changes this to products with every chosen tag.
- A category that still has products cannot be deleted.
- An unknown category or tag in the address shows an error and no products.
- Search looks at the description only and ignores capitals. With several words, a product must contain all of them, in any order.
- Prices cannot be negative.
- The settings are for running locally: debug mode is on and the database is SQLite. A live site would turn debug off, set its own secret key and use PostgreSQL.

## Use of AI

TODO (Ciaran): say what Claude wrote, what you changed and added, and how you checked it.
