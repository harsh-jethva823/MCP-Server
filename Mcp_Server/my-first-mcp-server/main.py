from mcp.server.fastmcp import FastMCP
from datetime import datetime
from typing import Dict
import sys

# Create MCP Server
mcp = FastMCP("my-python-server")

# In-memory database
employees = {
    "EMP001": {"name": "Ram", "leave_balance": 12},
    "EMP002": {"name": "Amit", "leave_balance": 10},
    "EMP003": {"name": "Priya", "leave_balance": 15},
}

leave_requests = []
leave_counter = 1


@mcp.tool()
def apply_leave(employee_id: str, days: int, reason: str, start_date: str) -> Dict:
    """Apply for leave for an employee"""
    global leave_counter

    if employee_id not in employees:
        return {"status": "error", "message": "Employee not found"}
    if days <= 0:
        return {"status": "error", "message": "Leave days must be greater than 0"}
    if employees[employee_id]["leave_balance"] < days:
        return {"status": "error", "message": f"Insufficient leave balance. Available: {employees[employee_id]['leave_balance']}"}

    leave_request = {
        "leave_id": f"LEAVE{leave_counter:03d}",
        "employee_id": employee_id,
        "employee_name": employees[employee_id]["name"],
        "days": days,
        "reason": reason,
        "start_date": start_date,
        "status": "Pending",
        "applied_on": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    leave_requests.append(leave_request)
    leave_counter += 1

    return {"status": "success", "message": "Leave applied successfully", "leave_request": leave_request}


@mcp.tool()
def check_leave_balance(employee_id: str) -> Dict:
    """Check leave balance for an employee"""
    if employee_id not in employees:
        return {"status": "error", "message": "Employee not found"}

    return {
        "status": "success",
        "employee_id": employee_id,
        "employee_name": employees[employee_id]["name"],
        "leave_balance": employees[employee_id]["leave_balance"]
    }


@mcp.tool()
def approve_leave(leave_id: str) -> Dict:
    """Approve a pending leave request"""
    for leave in leave_requests:
        if leave["leave_id"] == leave_id:
            if leave["status"] != "Pending":
                return {"status": "error", "message": f"Leave request already {leave['status']}"}

            employee_id = leave["employee_id"]
            days = leave["days"]

            if employees[employee_id]["leave_balance"] < days:
                return {"status": "error", "message": "Cannot approve leave due to insufficient balance"}

            employees[employee_id]["leave_balance"] -= days
            leave["status"] = "Approved"
            return {"status": "success", "message": "Leave approved successfully", "leave_request": leave}

    return {"status": "error", "message": "Leave request not found"}


@mcp.tool()
def reject_leave(leave_id: str) -> Dict:
    """Reject a pending leave request"""
    for leave in leave_requests:
        if leave["leave_id"] == leave_id:
            if leave["status"] != "Pending":
                return {"status": "error", "message": f"Leave request already {leave['status']}"}

            leave["status"] = "Rejected"
            return {"status": "success", "message": "Leave rejected successfully", "leave_request": leave}

    return {"status": "error", "message": "Leave request not found"}


@mcp.tool()
def list_leave_requests() -> Dict:
    """List all leave requests"""
    return {
        "status": "success",
        "total_requests": len(leave_requests),
        "leave_requests": leave_requests
    }


@mcp.tool()
def get_employee_leave_history(employee_id: str) -> Dict:
    """Get all leave requests for a specific employee"""
    if employee_id not in employees:
        return {"status": "error", "message": "Employee not found"}

    employee_leaves = [leave for leave in leave_requests if leave["employee_id"] == employee_id]
    return {
        "status": "success",
        "employee_id": employee_id,
        "employee_name": employees[employee_id]["name"],
        "leave_requests": employee_leaves
    }


@mcp.resource("employee://{employee_id}")
def get_employee_details(employee_id: str) -> str:
    """Get employee details as a resource"""
    if employee_id not in employees:
        return "Employee not found"
    employee = employees[employee_id]
    return f"Employee ID: {employee_id}, Name: {employee['name']}, Leave Balance: {employee['leave_balance']}"


if __name__ == "__main__":
    print("LeaveManagementServer starting...", file=sys.stderr)
    mcp.run(transport="stdio")  # ✅ Critical fix
# from mcp.server.fastmcp import FastMCP
#
# mcp = FastMCP("my-python-server")
#
# @mcp.tool()
# def add(a: int, b: int) -> int:
#     """Add two numbers"""
#     return a + b
#
# if __name__ == "__main__":
#     mcp.run()