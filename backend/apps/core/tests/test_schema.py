import json

import pytest
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_openapi_schema_endpoint():
    response = APIClient().get("/api/v1/schema/", {"format": "json"})

    assert response.status_code == 200
    data = json.loads(response.content)
    assert data["openapi"].startswith("3.")
    assert data["info"]["title"] == "Kintsugi Studio API"
    assert "/api/v1/services/" in data["paths"]
