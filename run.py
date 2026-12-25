import json
import sys
import yaml


def fake_ai_reply(rendered_prompt: str) -> str:
    # Manual stand-in so you can test with zero API cost.
    # Later, swap this body with your real AI API call.
    if "store hours" in rendered_prompt.lower():
        return '{"reply": "Refunds take 5 days. Open 9am-6pm.", "days": 5}'
    return '{"reply": "Refunds take 5 days.", "days": 5}'


def load_prompt(path: str = "prompt.txt") -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def render_prompt(template: str, user_input: str) -> str:
    return template.replace("{{input}}", user_input)


def check_case(case: dict, reply: str) -> list[str]:
    errors = []

    # Rule 1: Must be valid JSON (structured text like {"a": 1})
    if case.get("must_be_json"):
        try:
            json.loads(reply)
        except json.JSONDecodeError:
            errors.append("Reply is not valid JSON")

    # Rule 2: Must include a required phrase
    required = case.get("must_contain")
    if required and required not in reply:
        errors.append(f"Missing required text: {required}")

    for phrase in case.get("must_contain_all", []):
        if phrase not in reply:
            errors.append(f"Missing required text: {phrase}")

    # Rule 3: Must NOT include a banned phrase
    forbidden = case.get("must_not_contain")
    if forbidden and forbidden in reply:
        errors.append(f"Found banned text: {forbidden}")

    return errors


def main() -> None:
    with open("tests.yaml", "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    prompt_template = load_prompt()
    failed = False

    for case in data["cases"]:
        rendered_prompt = render_prompt(prompt_template, case["input"])
        reply = fake_ai_reply(rendered_prompt)
        errors = check_case(case, reply)

        if errors:
            failed = True
            print(f"FAIL  {case['name']}: {', '.join(errors)}")
        else:
            print(f"PASS  {case['name']}")

    # Exit code 1 tells GitHub Actions: "Mark this check as a red X."
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()