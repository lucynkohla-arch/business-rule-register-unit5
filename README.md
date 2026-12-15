# Business Rule Register — Unit 5

I developed this local, single-user Python console project with Codex assistance.

## Download and run

Open [Releases](https://github.com/lucynkohla-arch/business-rule-register-unit5/releases) and download **BusinessRuleRegister-Windows-v1.0.0.zip**. Extract the complete ZIP, then open **Windows/BusinessRuleRegister.exe**, keeping **Windows/_internal** beside it. The application saves records in **Windows/rules.json**.

The ZIP includes my briefing, complete source and compiled Python bytecode, requirements, class diagram, flowchart, guided coding exercise, testing screenshots and runtime notices.

## Using the register

Menu: 1 Create, 2 View all, 3 Confirm, 4 Edit, 5 Exit. Record a description, source, department and category. Categories are Business, Regulatory, Compliance or Other. Project number and expiry are optional. Enter dates as YYYY-MM-DD. On editing, Enter keeps a value and - clears an optional value. Changing rule details clears the previous confirmation.

Read [rule_register.py](rule_register.py) for the application source. In a suitable Python environment, run `python rule_register.py`. Source mode saves its own rules.json beside the script.

## My work and testing

I defined the requirements, completed guided class, input, initialisation and validation exercises, corrected an attribute and saved-file mismatch, and personally tested creating, viewing, confirming and editing rules. I also closed and reopened the executable to check that records were retained. Codex supplied tutoring, the expanded application code and packaging. My briefing includes the guided code and screenshots.

I ran and tested the executable on my laptop after switching Smart App Control off.
