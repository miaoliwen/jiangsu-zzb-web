import base64

import pytest
from fastapi.testclient import TestClient
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

from app.main import app
from app.services import data_store
from app.services.data_store import store


def make_client() -> TestClient:
    store.__post_init__()
    return TestClient(app)


def encrypt_for_auth(client: TestClient, value: str) -> tuple[str, str]:
    key_response = client.get("/auth/public-key")
    payload = key_response.json()
    public_key = serialization.load_pem_public_key(
        payload["publicKeyPem"].encode("utf-8")
    )
    ciphertext = public_key.encrypt(
        value.encode("utf-8"),
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )
    return payload["keyId"], base64.b64encode(ciphertext).decode("utf-8")


def test_health() -> None:
    client = make_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "backend": "memory",
        "database": "not_configured",
    }


def test_login_sets_cookie() -> None:
    client = make_client()
    response = client.post(
        "/auth/login",
        json={"email": "student@denkoge.cn", "password": "12345678"},
    )
    assert response.status_code == 200
    assert response.json()["user"]["role"] == "student"
    assert "dg_token" in response.cookies


def test_encrypted_login_sets_cookie() -> None:
    client = make_client()
    key_id, encrypted_email = encrypt_for_auth(client, "student@denkoge.cn")
    _, encrypted_password = encrypt_for_auth(client, "12345678")

    response = client.post(
        "/auth/login",
        json={
            "keyId": key_id,
            "encryptedEmail": encrypted_email,
            "encryptedPassword": encrypted_password,
        },
    )

    assert response.status_code == 200
    assert response.json()["user"]["role"] == "student"
    assert "dg_token" in response.cookies


def test_encrypted_register_creates_account() -> None:
    client = make_client()
    key_id, encrypted_email = encrypt_for_auth(client, "cipher-user@denkoge.cn")
    _, encrypted_password = encrypt_for_auth(client, "12345678")

    response = client.post(
        "/auth/register",
        json={
            "name": "加密用户",
            "keyId": key_id,
            "encryptedEmail": encrypted_email,
            "encryptedPassword": encrypted_password,
        },
    )

    assert response.status_code == 200
    assert response.json()["user"]["email"] == "cipher-user@denkoge.cn"
    assert "dg_token" in response.cookies


def test_registered_account_persists_after_store_restart(tmp_path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(data_store, "_REGISTERED_USERS_FILE", tmp_path / "registered_users.json")
    client = make_client()

    response = client.post(
        "/auth/register",
        json={"name": "持久用户", "email": "persist@denkoge.cn", "password": "12345678"},
    )

    assert response.status_code == 200
    assert "dg_token" in response.cookies

    restarted_client = make_client()
    login = restarted_client.post(
        "/auth/login",
        json={"email": "persist@denkoge.cn", "password": "12345678"},
    )

    assert login.status_code == 200
    assert login.json()["user"]["email"] == "persist@denkoge.cn"
    assert "dg_token" in login.cookies


def test_new_demo_account_can_login() -> None:
    client = make_client()
    response = client.post(
        "/auth/login",
        json={"email": "demo2026@denkoge.cn", "password": "Dkg2026!Pass"},
    )

    assert response.status_code == 200
    assert response.json()["user"]["role"] == "student"


def test_questions_requires_auth() -> None:
    client = make_client()
    assert client.get("/questions").status_code == 401


def test_questions_endpoint_hides_answers() -> None:
    client = make_client()
    client.post(
        "/auth/login",
        json={"email": "student@denkoge.cn", "password": "12345678"},
    )
    response = client.get("/questions")
    assert response.status_code == 200
    payload = response.json()
    assert payload["questions"]
    assert "subjectName" in payload
    assert "answer" not in payload["questions"][0]


def test_admin_requires_admin_role() -> None:
    client = make_client()

    anonymous = client.get("/admin/overview")
    assert anonymous.status_code == 401

    client.post(
        "/auth/login",
        json={"email": "student@denkoge.cn", "password": "12345678"},
    )
    student = client.get("/admin/overview")
    assert student.status_code == 403

    admin_client = make_client()
    admin_client.post(
        "/auth/login",
        json={"email": "admin@denkoge.cn", "password": "12345678"},
    )
    admin = admin_client.get("/admin/overview")
    assert admin.status_code == 200


def test_unknown_question_filter_returns_404() -> None:
    client = make_client()
    client.post(
        "/auth/login",
        json={"email": "student@denkoge.cn", "password": "12345678"},
    )
    response = client.get("/questions?question=9999")
    assert response.status_code == 404


def test_duplicate_submission_updates_existing_progress_record() -> None:
    client = make_client()
    client.post(
        "/auth/login",
        json={"email": "student@denkoge.cn", "password": "12345678"},
    )

    before = client.get("/progress/stats").json()["totalAnswered"]
    payload = {"answers": [{"questionId": 1, "answer": ["B"]}]}

    assert client.post("/practice/submit", json=payload).status_code == 200
    after_first = client.get("/progress/stats").json()["totalAnswered"]
    assert after_first == before

    assert client.post("/practice/submit", json=payload).status_code == 200
    after_second = client.get("/progress/stats").json()["totalAnswered"]
    assert after_second == after_first


def test_manual_review_questions_are_not_auto_graded() -> None:
    client = make_client()
    client.post(
        "/auth/login",
        json={"email": "student@denkoge.cn", "password": "12345678"},
    )

    before = client.get("/progress/stats").json()
    response = client.post(
        "/practice/submit",
        json={"answers": [{"questionId": 4, "answer": ["submitted_for_review"]}]},
    )

    assert response.status_code == 200
    analysis = response.json()["analyses"][0]
    assert analysis["reviewStatus"] == "manual_review_required"
    assert analysis["isCorrect"] is False

    after = client.get("/progress/stats").json()
    assert after["totalAnswered"] == before["totalAnswered"] + 1
    assert after["totalWrong"] == before["totalWrong"]


def test_ai_generate_returns_compatible_drafts_without_llm_config() -> None:
    client = make_client()
    client.post(
        "/auth/login",
        json={"email": "student@denkoge.cn", "password": "12345678"},
    )

    response = client.post(
        "/ai/generate",
        json={
            "subject": "江苏专转本计算机类专业课",
            "chapter": "数据库基础",
            "type": "single_choice",
            "difficulty": "medium",
            "count": 2,
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert len(payload) == 2
    assert payload[0]["type"] == "single_choice"
    assert payload[0]["difficulty"] == "medium"
    assert len(payload[0]["options"]) == 4
    assert payload[0]["answer"] == ["A"]


def test_ai_recommend_returns_title_and_description() -> None:
    client = make_client()
    client.post(
        "/auth/login",
        json={"email": "student@denkoge.cn", "password": "12345678"},
    )

    response = client.get("/ai/recommend")

    assert response.status_code == 200
    payload = response.json()
    assert payload["title"]
    assert payload["description"]
