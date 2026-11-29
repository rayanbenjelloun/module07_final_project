# main.py
# Author: Rayan Benjelloun

import sys

from agent import SupportChatbot
from database import (
    all_sales,
    approve_request,
    create_tables,
    reject_request,
    waiting_requests,
)
from keyword_model import KeywordModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import GroceryTools


def main():
    create_tables(DB_FILE)

    if "--keyword" in sys.argv:
        model = KeywordModel()
    else:
        from ollama_model import OllamaModel

        model = OllamaModel(MODEL_NAME)

    bot = SupportChatbot(
        "Corner Fresh Market", INSTRUCTIONS, GroceryTools(DB_FILE), model
    )

    print("Type a message, or type quit to stop.")
    while True:
        message = input("You: ")
        if message.strip().lower() == "quit":
            break
        print(f"{bot.name}: {bot.respond(message)}")

    print(f"Messages in this conversation: {len(bot.history)}")
    print("Staff review")

    for request in waiting_requests(DB_FILE):
        request_id = request["request_id"]
        proposed_amount = request["proposed_amount_cents"] / 100
        print(
            f"Request {request_id}: sale {request['sale_id']} → ${proposed_amount:,.2f}"
        )

        answer = input("Approve? yes or no: ").strip().lower()
        if answer == "yes":
            print(approve_request(DB_FILE, request_id))
        elif answer == "no":
            print(reject_request(DB_FILE, request_id))
        else:
            print(f"Request {request_id} is still pending.")

    for sale in all_sales(DB_FILE):
        amount = sale["amount_cents"] / 100
        print(
            f"{sale['sale_id']} | {sale['department']} | "
            f"{sale['sales_date']} | ${amount:,.2f}"
        )


if __name__ == "__main__":
    main()
