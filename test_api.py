
import httpx

import os

BASE_URL = os.getenv(
    "BASE_URL",
    "http://localhost:8010"
)


def test_home_api():                                    # http://127.0.0.1:8010/
    response = httpx.get(f"{BASE_URL}/")

    assert response.status_code == 200
    assert "welcome" in response.json()["message"]


def test_model_info():
    response = httpx.get(f"{BASE_URL}/model-info")

    assert response.status_code == 200
    data = response.json()

    assert "scope" in data
    assert "intercept" in data
    assert "formula" in data


def test_marks_prediction():
    response = httpx.post(
        f"{BASE_URL}/marks",
        json={"x": 6}
    )

    assert response.status_code == 200

    result = response.json()

    assert "predicted marks" in result
    assert abs(result["predicted marks"] - 60.0) < 0.01


def test_invalid_input():
    response = httpx.post(
        f"{BASE_URL}/marks",
        json={"x": "invalid"}
    )

    assert response.status_code == 422
