import database
from agent import SupportChatbot
from fake_model import FakeModel
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from tools import GroceryTools


class SilentModel:
    """Stand in for an unavailable Ollama model."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Build the agent with a fresh database for each test."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot(
        "Corner Fresh Market", "Be helpful.", GroceryTools(db_file), model
    )


def test_agent_reads_department_sales(tmp_path):
    model = FakeModel(
        [
            {
                "tool": "get_department_sales",
                "arguments": {
                    "department_name": "Produce",
                    "start_date": "2026-11-19",
                    "end_date": "2026-11-20",
                },
            },
            {"text": "Produce recorded $780.00 in sales."},
        ]
    )
    bot = make_bot(tmp_path, model)

    bot.respond("How much did Produce sell from 2026-11-19 to 2026-11-20?")

    assert any(
        message["role"] == "tool"
        and message["content"] == "Produce recorded $780.00 in sales."
        for message in bot.history
    )


def test_agent_refuses_a_correction_amount_staff_never_gave(tmp_path):
    model = FakeModel(
        [
            {
                "tool": "request_sales_correction",
                "arguments": {
                    "department_name": "Produce",
                    "sales_date": "2026-11-20",
                    "corrected_amount_cents": 42550,
                },
            },
            {"text": "What is the corrected amount?"},
        ]
    )
    bot = make_bot(tmp_path, model)

    bot.respond("Please correct Produce sales for 2026-11-20.")

    assert database.waiting_requests(bot.tools.db_file) == []


def test_keyword_fallback_reads_department_sales(tmp_path):
    bot = make_bot(tmp_path, FallbackModel(SilentModel(), KeywordModel()))

    reply = bot.respond("How much did Produce sell from 2026-11-19 to 2026-11-20?")

    assert "Produce recorded $780.00 in sales." in reply
