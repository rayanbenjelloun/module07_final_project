import database


def make_db(tmp_path):
    """Create a fresh database for one test."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    departments_before = database.query_all(
        db_file, "SELECT * FROM departments ORDER BY department_id"
    )
    sales_before = database.all_sales(db_file)

    database.create_tables(db_file)

    assert (
        database.query_all(db_file, "SELECT * FROM departments ORDER BY department_id")
        == departments_before
    )
    assert database.all_sales(db_file) == sales_before
    assert database.waiting_requests(db_file) == []


def test_find_sale_needs_the_exact_id(tmp_path):
    db_file = make_db(tmp_path)

    assert database.find_sale(db_file, 101)["amount_cents"] == 41000
    assert database.find_sale(db_file, 10) is None


def test_sql_text_in_a_sale_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)

    assert database.find_sale(db_file, "SELECT 101") is None


def test_change_request_gets_an_id_and_waits(tmp_path):
    db_file = make_db(tmp_path)

    request_id = database.add_change_request(db_file, 101, 42550)
    request = database.find_request(db_file, request_id)

    assert isinstance(request_id, int)
    assert request["status"] == "pending"
    assert request["proposed_amount_cents"] == 42550
    assert database.waiting_requests(db_file) == [request]
    assert database.find_sale(db_file, 101)["amount_cents"] == 41000


def test_approval_changes_the_sale_once(tmp_path):
    db_file = make_db(tmp_path)
    request_id = database.add_change_request(db_file, 101, 42550)

    assert (
        database.approve_request(db_file, request_id)
        == f"Request {request_id} approved."
    )
    assert database.find_sale(db_file, 101)["amount_cents"] == 42550
    assert (
        database.approve_request(db_file, request_id)
        == f"Request {request_id} is already approved."
    )
    assert database.waiting_requests(db_file) == []


def test_rejection_leaves_the_sale_unchanged(tmp_path):
    db_file = make_db(tmp_path)
    request_id = database.add_change_request(db_file, 101, 42550)

    assert (
        database.reject_request(db_file, request_id)
        == f"Request {request_id} rejected."
    )
    assert (
        database.approve_request(db_file, request_id)
        == f"Request {request_id} is already rejected."
    )
    assert database.find_sale(db_file, 101)["amount_cents"] == 41000
    assert database.waiting_requests(db_file) == []
