from datetime import date

import database


class GroceryTools:
    """Provide sales lookups and correction tools for the grocery store."""

    def __init__(self, db_file):
        self.db_file = db_file

    def get_department_sales(self, department_name, start_date, end_date):
        """Report one department's sales over an inclusive date range.

        Args:
            department_name: The department name, like Produce.
            start_date: The first date in YYYY-MM-DD format.
            end_date: The last date in YYYY-MM-DD format.
        """
        if not department_name.strip():
            return "Please give the department name."

        try:
            start = date.fromisoformat(start_date)
            end = date.fromisoformat(end_date)
        except ValueError:
            return "Please use YYYY-MM-DD for both dates."

        if start.isoformat() != start_date or end.isoformat() != end_date:
            return "Please use YYYY-MM-DD for both dates."

        if start > end:
            return "The start date must be on or before the end date."

        result = database.get_department_sales(
            self.db_file, department_name.strip(), start_date, end_date
        )
        if result is None:
            return "No sales records were found for that department and date range."

        total = result["total_cents"] / 100
        return f"{result['department']} recorded ${total:,.2f} in sales."

    def rank_departments(self, start_date, end_date):
        """Rank departments by recorded sales over an inclusive date range.

        Args:
            start_date: The first date in YYYY-MM-DD format.
            end_date: The last date in YYYY-MM-DD format.
        """
        try:
            start = date.fromisoformat(start_date)
            end = date.fromisoformat(end_date)
        except (TypeError, ValueError):
            return "Please use YYYY-MM-DD for both dates."

        if start.isoformat() != start_date or end.isoformat() != end_date:
            return "Please use YYYY-MM-DD for both dates."

        if start > end:
            return "The start date must be on or before the end date."

        rows = database.rank_departments(self.db_file, start_date, end_date)
        if not rows:
            return "No sales records were found for that date range."

        return "\n".join(
            f"{rank}. {row['department']}: ${row['total_cents'] / 100:,.2f}"
            for rank, row in enumerate(rows, start=1)
        )

    def request_sales_correction(
        self, department_name, sales_date, corrected_amount_cents
    ):
        """File a sales correction for manager review.

        Args:
            department_name: The department name, like Produce.
            sales_date: The date of the sale in YYYY-MM-DD format.
            corrected_amount_cents: The proposed total in whole cents.
        """
        department_name = department_name.strip()
        if not department_name:
            return "Please give the department name."

        try:
            parsed_date = date.fromisoformat(sales_date)
        except (TypeError, ValueError):
            return "Please use YYYY-MM-DD for the sales date."

        if parsed_date.isoformat() != sales_date:
            return "Please use YYYY-MM-DD for the sales date."

        try:
            amount_cents = int(str(corrected_amount_cents).strip())
        except ValueError:
            return "Please give the corrected amount in whole cents."

        if not 0 <= amount_cents <= 2**63 - 1:
            return "Please give a valid nonnegative amount in cents."

        sale = database.query_one(
            self.db_file,
            """
            SELECT daily_sales.sale_id
            FROM daily_sales
            JOIN departments ON daily_sales.department_id = departments.department_id
            WHERE departments.name = ? COLLATE NOCASE
              AND daily_sales.sales_date = ?
            """,
            (department_name, sales_date),
        )
        if sale is None:
            return "No sales record was found for that department and date."

        request_id = database.add_change_request(
            self.db_file, sale["sale_id"], amount_cents
        )
        return f"Request {request_id} is pending manager review."

    def check_request(self, request_id):
        """Report the status of a sales correction request.

        Args:
            request_id: The request number, like 3.
        """
        try:
            number = int(str(request_id).strip())
        except ValueError:
            return "Please give a request number, like 3."

        if not 1 <= number <= 2**63 - 1:
            return "Please give a valid request number."

        request = database.find_request(self.db_file, number)
        if request is None:
            return f"No request {number} was found."

        return f"Request {number} is {request['status']}."

    def tool_list(self):
        """Return the tools available to the model."""
        return [
            self.get_department_sales,
            self.rank_departments,
            self.request_sales_correction,
            self.check_request,
        ]

    def run(self, name, arguments, history):
        """Check a tool request before running it."""
        tool_arguments = {
            "get_department_sales": ("department_name", "start_date", "end_date"),
            "rank_departments": ("start_date", "end_date"),
            "request_sales_correction": (
                "department_name",
                "sales_date",
                "corrected_amount_cents",
            ),
            "check_request": ("request_id",),
        }

        if name not in tool_arguments:
            return f"There is no tool named {name}."

        values = {}
        for key in tool_arguments[name]:
            value = self.clean(arguments, key)
            label = key.replace("_", " ")

            if not value:
                return f"Please give the {label}."
            if not self.customer_said(history, value):
                return f"Please provide the {label} in the chat."

            values[key] = value

        tool = getattr(self, name)
        return tool(**values)

    def clean(self, arguments, key):
        """Return one argument as text without extra spaces."""
        value = arguments.get(key)
        return "" if value is None else str(value).strip()

    def words(self, text):
        """Normalize case and strip punctuation around each word."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Return True if a user message contains the given value."""
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False
