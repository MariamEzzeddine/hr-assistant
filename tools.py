import sqlite3
from contextlib import closing
from dataclasses import dataclass
from langchain.tools import tool, ToolRuntime
from pydantic import BaseModel, Field
from model import llm
from policy_search import search_policies

@tool
def search_company_policies(query: str) -> list[dict]:
    """Search the employee handbook for company rules and benefits, such as
    leave, remote work, salary, insurance, equipment or conduct.

    Args:
        query: What to look for, for example "remote work days per week".
    """
    return [
        {"policy": chunk.metadata["topic"], "text": chunk.page_content}
        for chunk, score in search_policies(query)
    ]

class InterviewQuestions(BaseModel):
    questions: list[str] = Field(description="Interview questions for the job role")


@tool
def generate_interview_questions(job_role: str) -> list[str]:
    """Generate interview questions for a job role.

    Args:
        job_role: The job title, for example "Data Scientist".
    """
    structured_llm = llm.with_structured_output(InterviewQuestions)
    result = structured_llm.invoke(
        f"Write 5 interview questions for a {job_role}. "
        "Include 3 technical and 2 behavioral questions."
    )
    return result.questions


@dataclass
class UserContext:
    employee_id: str


def find_employee(employee_id: str) -> dict | None:
    with closing(sqlite3.connect("hr.db")) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT * FROM employees WHERE employee_id = ?",
            (employee_id,),
        ).fetchone()
    return dict(row) if row else None


@tool
def check_leave_balance(runtime: ToolRuntime[UserContext]) -> dict:
    """Get the remaining leave days of the logged-in employee."""
    employee = find_employee(runtime.context.employee_id)
    if employee is None:
        return {"error": "Your employee record was not found."}
    return {
        "employee_id": employee["employee_id"],
        "remaining_leave_days": employee["leave_balance"],
    }


@tool
def get_employee_details(runtime: ToolRuntime[UserContext]) -> dict:
    """Get the name, email, department, role and hire date of the logged-in employee."""
    employee = find_employee(runtime.context.employee_id)
    if employee is None:
        return {"error": "Your employee record was not found."}
    return {
        "employee_id": employee["employee_id"],
        "name": employee["name"],
        "email": employee["email"],
        "department": employee["department"],
        "role": employee["role"],
        "hire_date": employee["hire_date"],
    }