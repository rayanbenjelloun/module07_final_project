import database
from tools import GroceryTools


def make_tools(tmp_path):
    """Create tools backed by a fresh test database."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return GroceryTools(db_file)


def customer(text):
    """Build a chat history with one staff message."""
    return [{"role": "user", "content": text}]


def test_lookup_uses_values_from_a_sentence(tmp_path):
    tools = make_tools(tmp_path)
    arguments = {
        "department_name": "Produce",
        "start_date": "2026-11-19",
        "end_date": "2026-11-20",
    }
    history = customer("How much did Produce sell from 2026-11-19 to 2026-11-20?")

    reply = tools.run("get_department_sales", arguments, history)

    assert reply == "Produce recorded $780.00 in sales."


def test_correction_waits_for_approval(tmp_path):
    tools = make_tools(tmp_path)
    arguments = {
        "department_name": "Produce",
        "sales_date": "2026-11-20",
        "corrected_amount_cents": 42550,
    }
    history = customer("Correct Produce sales on 2026-11-20 to 42550 cents.")

    reply = tools.run("request_sales_correction", arguments, history)

    assert "pending manager review" in reply
    requests = database.waiting_requests(tools.db_file)
    assert len(requests) == 1
    assert requests[0]["proposed_amount_cents"] == 42550
    assert database.find_sale(tools.db_file, 101)["amount_cents"] == 41000


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run("unknown_tool", {}, customer("Show me sales."))

    assert reply == "There is no tool named unknown_tool."


def test_missing_value_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    arguments = {"start_date": "2026-11-19"}

    reply = tools.run("rank_departments", arguments, customer("Start on 2026-11-19."))

    assert reply == "Please give the end date."


def test_department_staff_never_typed_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    arguments = {
        "department_name": "Bakery",
        "start_date": "2026-11-19",
        "end_date": "2026-11-20",
    }
    history = customer("How much did Produce sell from 2026-11-19 to 2026-11-20?")

    reply = tools.run("get_department_sales", arguments, history)

    assert reply == "Please provide the department name in the chat."
