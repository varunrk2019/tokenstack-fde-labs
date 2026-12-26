"""Exercise 1 solution: add a date tool to the step 3 agent. Adding a tool = a function + a schema."""
import _path, datetime, json
import step3_tool_calling as s3
from tools import TOOLS, TOOL_SCHEMAS


def days_until(date: str) -> str:
    try:
        d = datetime.date.fromisoformat(date)
    except ValueError:
        return "ERROR: use YYYY-MM-DD"
    return str((d - datetime.date.today()).days)


TOOLS["days_until"] = days_until
TOOL_SCHEMAS.append({"type": "function", "function": {
    "name": "days_until", "description": "Number of days from today until a date (YYYY-MM-DD).",
    "parameters": {"type": "object", "properties": {"date": {"type": "string"}}, "required": ["date"]}}})

if __name__ == "__main__":
    print("direct tool test:", days_until("2027-03-01"), "days")
    print("ANSWER:", s3.run("How many days are left until Acme Robotics' vendor renewal on 2027-03-01?"))
