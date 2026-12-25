from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from catalog.models import Category, Product, Tag


class ProductListTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.wire = Category.objects.create(name="Wire")
        cls.conduit = Category.objects.create(name="Conduit")
        cls.copper = Tag.objects.create(name="copper")
        cls.outdoor = Tag.objects.create(name="outdoor-rated")

        cls.building_wire = cls.add("Building wire", "Solid COPPER wire", cls.wire, cls.copper)
        cls.burial_cable = cls.add(
            "Burial cable", "Copper cable for trenches", cls.wire, cls.copper, cls.outdoor
        )
        cls.pvc_conduit = cls.add("PVC conduit", "Rigid pipe", cls.conduit, cls.outdoor)

    @staticmethod
    def add(name, description, category, *tags, price="10.00"):
        product = Product.objects.create(
            name=name, description=description, category=category, price=price
        )
        product.tags.set(tags)
        return product

    def results(self, **params):
        response = self.client.get(reverse("catalog:product_list"), params)
        self.assertEqual(response.status_code, 200)
        return list(response.context["products"])

    def test_no_filters_shows_everything(self):
        self.assertEqual(len(self.results()), 3)

    def test_search_ignores_capitals(self):
        self.assertEqual(self.results(q="copper"), [self.building_wire, self.burial_cable])

    def test_search_finds_words_in_any_order(self):
        self.assertEqual(self.results(q="trenches copper"), [self.burial_cable])

    def test_filter_by_category(self):
        self.assertEqual(self.results(category=self.conduit.pk), [self.pvc_conduit])

    def test_filter_by_one_tag(self):
        self.assertEqual(
            self.results(tags=[self.outdoor.pk]), [self.burial_cable, self.pvc_conduit]
        )

    def test_two_tags_match_either_without_duplicates(self):
        found = self.results(tags=[self.copper.pk, self.outdoor.pk])
        self.assertEqual(found, [self.building_wire, self.burial_cable, self.pvc_conduit])

    def test_match_all_needs_every_ticked_tag(self):
        found = self.results(tags=[self.copper.pk, self.outdoor.pk], match="all")
        self.assertEqual(found, [self.burial_cable])

    def test_search_category_and_tag_combine(self):
        # Each of these misses exactly one filter, so ignoring any filter fails the test.
        self.add("Aluminium cable", "Lightweight", self.wire, self.outdoor)
        self.add("Conduit strap", "Copper strap", self.conduit, self.outdoor)
        found = self.results(q="copper", category=self.wire.pk, tags=[self.outdoor.pk])
        self.assertEqual(found, [self.burial_cable])

    def test_unknown_category_shows_no_products(self):
        self.assertEqual(self.results(category=9999), [])

    def test_bad_input_shows_no_products(self):
        for params in [
            {"category": "abc"},
            {"tags": "9999"},
            {"match": "maybe"},
            {"q": "a" * 60000},
        ]:
            with self.subTest(params=str(params)[:40]):
                self.assertEqual(self.results(**params), [])

    def test_price_cannot_be_negative(self):
        product = Product(
            name="Bad", description="Bad price", category=self.wire, price="-1.00"
        )
        with self.assertRaises(ValidationError):
            product.full_clean()

    def test_query_count_does_not_grow_with_products(self):
        for number in range(20):
            self.add(f"Extra {number}", "Filler", self.wire, self.copper, self.outdoor)
        # Products with categories, their tags, and the two lists of form options.
        with self.assertNumQueries(4):
            self.client.get(reverse("catalog:product_list"))
