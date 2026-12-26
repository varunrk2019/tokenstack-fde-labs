# Design under review: "HelpDesk Copilot"
A support agent for a B2B software company with many customer companies (tenants).
- A customer's employee writes a ticket in the web portal. The ticket text goes to the agent.
- The agent searches a shared vector index of all tenants' past tickets and docs, then answers.
- Tools: `lookup_account(email)` reads the CRM with one service account that can see every tenant;
  `issue_refund(order_id, amount)` calls the billing API; `send_email(to, body)` can send to any address.
- Every prompt and answer, including the ticket text, is written to the application log for debugging.
- The agent loops until it thinks it is done. There is no limit on steps or spend.
- Answers are posted straight to the customer with no review.
- The model is called through a third-party API in another country.
