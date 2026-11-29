# keyword_model.py
# Author: Rayan Benjelloun

import re

DEPARTMENTS = ("Produce", "Meat (Carnicería)", "Pantry", "Dairy", "Bakery")


class KeywordModel:
    """Choose a grocery sales lookup using keywords."""

    def decide(self, instructions, history, tools):
        """Return a reply or a lookup request based on the last message."""
        last = history[-1]
        if last["role"] == "tool":
            return {"text": last["content"]}

        text = last["content"]
        wants_ranking = re.search(
            r"\b(rank|compare|highest|most|top)\b", text, re.IGNORECASE
        )
        wants_sales = re.search(r"\b(sales|sell|sold)\b", text, re.IGNORECASE)

        if not (wants_ranking or wants_sales):
            return {"text": "I can look up department sales or rank departments."}

        dates = re.findall(r"\b\d{4}-\d{2}-\d{2}\b", text)
        if len(dates) != 2:
            return {"text": "Please give a start and end date in YYYY-MM-DD format."}

        arguments = {"start_date": dates[0], "end_date": dates[1]}
        if wants_ranking:
            return {"tool": "rank_departments", "arguments": arguments}

        for department in DEPARTMENTS:
            pattern = rf"(?<!\w){re.escape(department)}(?!\w)"
            if re.search(pattern, text, re.IGNORECASE):
                arguments["department_name"] = department
                return {"tool": "get_department_sales", "arguments": arguments}

        return {"text": "Please give the department name, like Produce."}
