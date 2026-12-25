# Product catalogue

A small Django project with products, categories and tags. One page lets you search product descriptions and filter by category and tags, in any combination. The sample data is a range of 20 electrical supplies.

## Setup

Requires Python 3.10 or newer.

```
git clone https://github.com/ciarannugentwdym/product-catalogue.git
cd product-catalogue
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata sample_data
python manage.py runserver
```

The search page is at http://127.0.0.1:8000/.

To use the admin, run `python manage.py createsuperuser` and go to http://127.0.0.1:8000/admin/.

## Tests

```
python manage.py test
```

GitHub Actions runs the tests on every push, then checks that the database and sample data load on a clean machine.

## Design decisions and assumptions

- **One category, many tags.** Each product belongs to one category and can have any number of tags. A category that still has products cannot be deleted.
- **Filters stack.** The view starts with every product and adds a filter for each choice, so search, category and tags work in any combination.
- **Ticking two tags shows products with either one.** That suits browsing. A switch changes it to products with every ticked tag.
- **Search needs every word, in any order.** It ignores capitals and looks only at the description.
- **The number of queries stays the same as the catalogue grows.** The unfiltered page takes 4, and a test checks that this does not rise when products are added.
- **Invalid input shows no products.** This covers an unknown category or tag, and searches over 200 characters. Prices cannot be negative.

## Limits

- The settings are for running locally, with debug mode on and SQLite as the database.
- Results are not split into pages, and `icontains` has to read every description. A much larger catalogue would need pages and PostgreSQL full-text search.

## Use of AI

I built this with Claude. We worked through the design together, including how the models link, how the filters combine and what ticking two tags should mean. Claude wrote the code and tests in the `catalog` app and the GitHub Actions workflow.

I asked for the tests to run on every push, and for a review of what could go wrong. The review found that a very long search crashed the page, negative prices were accepted and search only matched exact phrases. All three are fixed and tested.
