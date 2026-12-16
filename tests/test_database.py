
import database


def create_test_user():
    success, message = database.register_user(
        "testuser",
        "TestPassword123!"
    )

    assert success, message

    user = database.login_user(
        "testuser",
        "TestPassword123!"
    )

    assert user is not None
    return user["id"]


def test_add_and_read_transaction(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.init_db()

    user_id = create_test_user()

    database.add_transaction(
        "Expense",
        "Food",
        250,
        "2026-12-15",
        "Lunch",
        user_id=user_id
    )

    df = database.get_transactions(user_id=user_id)

    assert len(df) == 1
    assert df.iloc[0]["category"] == "Food"
    assert df.iloc[0]["amount"] == 250


def test_reject_invalid_amount(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.init_db()

    user_id = create_test_user()

    try:
        database.add_transaction(
            "Expense",
            "Food",
            0,
            "2026-12-15",
            user_id=user_id
        )
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError for zero amount")
