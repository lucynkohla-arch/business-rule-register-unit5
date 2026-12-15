"""Local single-user teaching prototype. AI-assisted; use fictional data only."""
from datetime import date
import json
from pathlib import Path
import sys


class BusinessRule:
    CATEGORIES = ("Business", "Regulatory", "Compliance", "Other")

    def __init__(self, rule_id, description, source, department, category,
                 project_number="", expiry_date="", captured_on=None,
                 confirmed_by="", confirmed_on=""):
        self.rule_id = rule_id
        self.description = self.required(description, "Description")
        self.source = self.required(source, "Source")
        self.department = self.required(department, "Department")
        category = category.strip().capitalize()
        if category not in self.CATEGORIES:
            raise ValueError("Category must be Business, Regulatory, Compliance or Other.")
        self.category = category
        self.project_number = project_number.strip()
        self.expiry_date = expiry_date.strip()
        if self.expiry_date:
            try:
                parsed = date.fromisoformat(self.expiry_date)
                if parsed.isoformat() != self.expiry_date:
                    raise ValueError()
            except ValueError:
                raise ValueError("Expiry date must be a real date in YYYY-MM-DD format.")
        self.captured_on = captured_on or date.today().isoformat()
        self.confirmed_by = confirmed_by
        self.confirmed_on = confirmed_on

    @staticmethod
    def required(value, field):
        value = value.strip()
        if not value:
            raise ValueError(f"{field} cannot be blank. Enter meaningful text.")
        if len(value) > 3000:
            raise ValueError(f"{field} must not exceed 3000 characters. You entered {len(value)}.")
        return value

    def is_expired(self):
        return bool(self.expiry_date and date.today() > date.fromisoformat(self.expiry_date))

    def confirm(self, name):
        name = self.required(name, "Confirmer name")
        if self.is_expired():
            raise ValueError("An expired rule cannot be confirmed.")
        self.confirmed_by = name
        self.confirmed_on = date.today().isoformat()

    def to_dict(self):
        return dict(vars(self))


class RuleRegister:
    def __init__(self, path):
        self.path = Path(path)
        self.rules = []
        if self.path.exists():
            try:
                records = json.loads(self.path.read_text(encoding="utf-8"))
                if not isinstance(records, list):
                    raise ValueError("Expected a list of rules.")
                self.rules = [BusinessRule(**record) for record in records]
                ids = [rule.rule_id for rule in self.rules]
                if any(type(i) is not int or i < 1 for i in ids) or len(set(ids)) != len(ids):
                    raise ValueError("Invalid or duplicate rule identifiers.")
            except (ValueError, TypeError, AttributeError) as error:
                raise ValueError(f"Cannot load saved records; file left unchanged: {error}")

    def get(self, rule_id):
        for rule in self.rules:
            if rule.rule_id == rule_id:
                return rule
        raise ValueError("Rule number not found.")

    def save(self):
        # Write a temporary file first; replace the saved file only after success.
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps([r.to_dict() for r in self.rules], indent=2), encoding="utf-8")
        temporary.replace(self.path)

    def create(self, details):
        rule_id = max((r.rule_id for r in self.rules), default=0) + 1
        rule = BusinessRule(rule_id, **details)
        self.rules.append(rule)
        try:
            self.save()
        except OSError:
            self.rules.pop()
            raise
        return rule

    def edit(self, rule_id, details):
        old = self.get(rule_id)
        # Validate a replacement before changing the original. Preserve capture date.
        updated = BusinessRule(rule_id, captured_on=old.captured_on, **details)
        changed = any(getattr(old, key) != getattr(updated, key) for key in details)
        if not changed:
            return False
        index = self.rules.index(old)
        self.rules[index] = updated  # New version starts awaiting confirmation.
        try:
            self.save()
        except OSError:
            self.rules[index] = old
            raise
        return True

    def confirm(self, rule_id, name):
        rule = self.get(rule_id)
        before = (rule.confirmed_by, rule.confirmed_on)
        rule.confirm(name)
        try:
            self.save()
        except OSError:
            rule.confirmed_by, rule.confirmed_on = before
            raise


def ask_details(existing=None):
    print("Categories: Business (internal policy), Regulatory (external requirement),")
    print("Compliance (internal control), Other. This classification is illustrative.")
    details = {}
    fields = (("description", "Description"), ("source", "Source"),
              ("department", "Responsible department"), ("category", "Category"),
              ("project_number", "Project number (optional)"),
              ("expiry_date", "Expiry date YYYY-MM-DD (optional)"))
    if existing:
        print("Enter keeps the current value; type - to clear an optional field.")
    for key, label in fields:
        current = getattr(existing, key) if existing else ""
        suffix = f" [{current}]" if existing else ""
        value = input(f"{label}{suffix}: ")
        if existing and value == "":
            value = current
        elif existing and value == "-" and key in ("project_number", "expiry_date"):
            value = ""
        details[key] = value
    return details


def display(rule):
    print(f"\nRule {rule.rule_id}: {rule.description}")
    print(f"Source: {rule.source} | Department: {rule.department}")
    print(f"Category: {rule.category} | Project: {rule.project_number or 'Not recorded'}")
    print(f"Captured: {rule.captured_on} | Expiry: {rule.expiry_date or 'No expiry date recorded'}")
    print("Applicability:", "Expired" if rule.is_expired() else "Not expired by recorded date; business review still required")
    print("Confirmation:", f"Confirmed by {rule.confirmed_by} on {rule.confirmed_on}"
          if rule.confirmed_by else "Awaiting confirmation")


def main():
    folder = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
    path = folder / "rules.json"
    print("BUSINESS RULE REGISTER - local single-user prototype")
    print("Fictional data only. Recorded names do not verify identity.")
    print("Records:", path)
    try:
        register = RuleRegister(path)
    except (ValueError, OSError) as error:
        print("Startup error:", error)
        return 1
    while True:
        print("\n1 Create | 2 View all | 3 Confirm | 4 Edit | 5 Exit")
        try:
            choice = input("Choose: ").strip()
            if choice == "1":
                rule = register.create(ask_details())
                print(f"Rule {rule.rule_id} saved. Awaiting confirmation.")
            elif choice == "2":
                if not register.rules:
                    print("No rules recorded.")
                for rule in register.rules:
                    display(rule)
            elif choice == "3":
                number = int(input("Rule number: "))
                register.get(number)
                register.confirm(number, input("Name of person confirming: "))
                print("Confirmation saved (recorded name; not authenticated approval).")
            elif choice == "4":
                number = int(input("Rule number: "))
                old = register.get(number)
                changed = register.edit(number, ask_details(old))
                print("Changes saved. Awaiting confirmation." if changed else "No change; confirmation retained.")
            elif choice == "5":
                print("Goodbye. Successful changes were saved automatically.")
                return 0
            else:
                print("Choose a menu number from 1 to 5.")
        except ValueError as error:
            print("Input error:", error)
        except OSError as error:
            print("Storage error; operation not saved:", error)
        except (EOFError, KeyboardInterrupt):
            print("\nClosed. Only successfully saved changes are retained.")
            return 0


if __name__ == "__main__":
    sys.exit(main())
