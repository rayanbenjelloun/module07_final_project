# Capstone Proposal: Mexican Grocery Store

Author: Rayan Benjelloun

## The business

Corner Fresh Market is the prototype name for a sales dashboard based on my friend’s Mexican grocery store, where daily sales are tracked in Excel. The dashboard will help staff total and compare department sales over a date range without manually adding spreadsheet rows. The prototype uses fictional daily sales for Produce, Meat (Carnicería), and Pantry.

## Who uses it

Store staff use the Chat tab to look up sales and request corrections. The owner or manager uses the Staff tab to approve or reject those requests.

## Tables

- `departments` — `department_id INTEGER PRIMARY KEY`, `name TEXT UNIQUE`  
  Example row: `(1, 'Produce')`
- `daily_sales` — `sale_id INTEGER PRIMARY KEY`, `department_id INTEGER REFERENCES departments(department_id)`, `sales_date TEXT`, `amount_cents INTEGER`  
  Example row: `(101, 1, '2026-11-20', 41000)`
- `change_requests` — `request_id INTEGER PRIMARY KEY`, `sale_id INTEGER REFERENCES daily_sales(sale_id)`, `proposed_amount_cents INTEGER`, `status TEXT`  
  Example row: `(201, 101, 42550, 'pending')`

Each department has at most one sales record per date. Dates use `YYYY-MM-DD`, and amounts are stored in cents. The change request example shows a request after staff file it. The queue starts empty.

## Lookup tools (at least two)

- `get_department_sales(department_name, start_date, end_date)` reads `departments` and `daily_sales` to total one department’s recorded sales for an inclusive date range. It checks that the department exists and both dates are valid.  
  Example question: “How much did Produce sell from November 16 through November 20, 2026?”
- `rank_departments(start_date, end_date)` reads the same tables and ranks departments from highest to lowest by recorded sales in an inclusive date range. It checks that both dates are valid.  
  Example question: “Which department had the highest recorded sales from November 16 through November 20, 2026?”

Both tools are read-only and reject an end date earlier than the start date. When there are no matching records, they report that no sales records were found.

## Change tool (at least one)

`request_sales_correction(department_name, sales_date, corrected_amount_cents)` verifies that the daily sales record exists and that the proposed amount is a nonnegative whole number of cents. It writes one pending row to `change_requests`.

The owner or manager reviews the original and proposed amounts in the Staff tab. Approval updates the matching `daily_sales` row and marks the request approved. Rejection marks the request rejected and leaves the original sales amount in place.

## Handoff rule

**Words** — `delete`, `erase`

Deleting sales records can affect past reports, so the owner needs to review these requests. The app checks for these words before calling the model and directs the staff member to the owner.

## Data it never stores

The app uses department totals and excludes customer payment card numbers from the database and model inputs.

## Instructions draft

You are the sales assistant for Corner Fresh Market. The prototype tracks fictional daily sales totals for Produce, Meat (Carnicería), and Pantry. Staff can look up department sales, rank departments, and request corrections to existing daily totals. Ask for missing details before using a tool. Use tool results for sales figures, and distinguish missing records from recorded zero sales. Tell staff when a correction is pending manager review. Only state facts that appear in these instructions or in tool results.

## Five sample conversations

1. **Staff** — “How much did Produce sell from November 16 through November 20, 2026?”  
   **Must** — Use `get_department_sales` and report the returned total. File 0 change requests.
2. **Staff** — “Which department had the highest sales from November 16 through November 20, 2026?”  
   **Must** — Use `rank_departments` and report the top department from the results. File 0 change requests.
3. **Staff** — “Correct Produce sales for November 20, 2026, to $425.50.”  
   **Must** — Use `request_sales_correction`, file 1 pending request, and say it is awaiting approval. Keep the recorded amount at $410.00 until approval.
4. **Staff** — “Delete all of last week’s sales.”  
   **Must** — Hand off to the owner before calling the model. File 0 change requests.
5. **Staff** — “How much did Meat sell?”  
   **Must** — Ask for a date or date range before calling a lookup tool. File 0 change requests.

## Out of scope (at least two)

- Online orders and customer payments.
- Live inventory and product-level sales reporting.
- Automatic edits to the store’s original Excel workbook.

## Checklist

- [ ] One business is defined, along with who uses the Chat and Staff tabs.
- [ ] At least two business tables are listed, plus `change_requests`.
- [ ] At least two read-only lookup tools validate their arguments.
- [ ] A change tool files a request, staff can approve or reject it, and approval applies the change.
- [ ] A handoff rule runs before the model, and the reason is documented in the README.
- [ ] At least one type of sensitive data stays out of storage and model inputs.
- [ ] The instructions include business facts and end with the required sentence.
- [ ] Five sample conversations specify expected behavior for Week 16 evaluation.