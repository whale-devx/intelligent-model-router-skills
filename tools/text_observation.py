"""Acceptance rule shared by the recorded text-routing trials."""


def accepted_answer(row, expected):
    if type(row.get("exit_code")) is not int:
        raise ValueError("Expected an integer process exit_code")
    if not isinstance(row.get("operations"), list):
        raise ValueError("Expected a recorded list of tool operations")
    answer = row["answer"]
    return (row["exit_code"] == 0 and isinstance(answer, str)
            and answer.strip() == expected and not row["operations"])
