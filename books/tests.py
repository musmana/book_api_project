# books/tests.py
import time
from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status


class VersioningTests(APITestCase):

    def setUp(self):
        self.client = APIClient()

    # ---------------------------------
    # URL PATH VERSIONING TESTS
    # ---------------------------------

    def test_url_path_versioning_v1(self):
        response = self.client.get("/v1/books/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["version"], "v1")

    def test_url_path_versioning_v2(self):
        response = self.client.get("/v2/books/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["version"], "v2")

    # ---------------------------------
    # QUERY PARAM VERSIONING TESTS
    # ---------------------------------

    def test_query_param_versioning_v1(self):
        response = self.client.get("/books/?version=1")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["version"], "v1")

    def test_query_param_versioning_v2(self):
        response = self.client.get("/books/?version=2")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["version"], "v2")

    # ---------------------------------
    # HEADER VERSIONING TEST
    # ---------------------------------

    def test_header_versioning(self):
        response = self.client.get(
            "/books/",
            HTTP_X_API_VERSION="2"   # send version in header
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["version"], "v2")


# ---------------------------------
# THROTTLING TESTS
# ---------------------------------

class ThrottlingTests(APITestCase):

    def setUp(self):
        self.client = APIClient()
        self.url = "/v1/books/"  # throttling applies here

    def test_throttle_limit(self):
        # User allowed 5 requests per minute
        for i in range(5):
            res = self.client.get(self.url)
            self.assertNotEqual(res.status_code, status.HTTP_429_TOO_MANY_REQUESTS)

        # 6th request should be throttled
        res = self.client.get(self.url)
        self.assertEqual(res.status_code, status.HTTP_429_TOO_MANY_REQUESTS)

    def test_throttle_reset(self):
        # Hit 5 times → OK
        for i in range(5):
            self.client.get(self.url)

        # 6th → Throttled
        res = self.client.get(self.url)
        self.assertEqual(res.status_code, 429)

        # Wait for throttle window to reset
        time.sleep(60)  # 1 minute (based on throttling config)

        # Now it should allow again
        res = self.client.get(self.url)
        self.assertNotEqual(res.status_code, 429)
