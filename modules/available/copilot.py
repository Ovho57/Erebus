"""JARVIS: the first NEXORA Copilot module.

This starter provides an offline command explainer. A real conversational AI
provider is not connected yet; provider setup will be added separately.
"""
import shlex

EXPLANATIONS = {
    "ls": "Lists files and folders in the current directory.",
    "pwd": "Prints the path of the current working directory.",
    "cd": "Changes the current working directory.",
    "mkdir": "Creates a new directory.",
    "touch": "Creates an empty file or updates its timestamp.",
    "cat": "Prints the contents of a text file.",
    "cp": "Copies a file or directory.",
    "mv": "Moves or renames a file or directory.",
    "rm": "Removes a file. Check the target carefully before running it.",
    "grep": "Searches file contents for lines matching a pattern.",
    "python": "Runs the Python interpreter.",
    "git": "Runs Git, a version-control system for tracking project changes.",
}

def explain(text: str) -> str:
    try:
        parts = shlex.split(text)
    except ValueError:
        return "I couldn't parse that command. Check its quotation marks."
    if not parts:
        return "Type a command after 'explain'."
    name = parts[0]
    message = EXPLANATIONS.get(name)
    if not message:
        return f"I don't have an offline explanation for '{name}' yet."
    return f"{name}: {message}"

def run() -> None:
    print("\nJARVIS / NEXORA COPILOT")
    print("Offline starter mode. AI model connection is not configured yet.")
    print("Commands: explain COMMAND, help, exit")
    while True:
        try:
            line = input("jarvis> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if line.lower() in ("exit", "quit"):
            return
        if line.lower() == "help":
            print("Use: explain ls -la")
        elif line.lower().startswith("explain "):
            print(explain(line[8:].strip()))
        elif line:
            print("This starter is offline. Try: explain " + line)
