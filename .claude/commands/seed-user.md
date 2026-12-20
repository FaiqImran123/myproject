# Claude Code Custom Slash Commands: Tool Permissions

## 1. YAML Frontmatter

YAML frontmatter defines the metadata and tool permissions of a custom slash command. It is placed at the beginning of the Markdown file between two `---` delimiters.

```yaml
---
description: Create a single dummy user in the database
allowed-tools: Read, Bash(python3:*)
---
```

- `description`: A concise explanation of the command's purpose. Begin with an action verb and describe its intended outcome.
- `allowed-tools`: Specifies tools and supported command patterns that are preapproved, subject to existing permission and security settings. Unlisted tools are not automatically prohibited.
- Markdown body: Defines the actual instructions and workflow.

## 2. Tool Permission Syntax

| Syntax | Meaning |
| --- | --- |
| `Read` | Preapproves reading files using the built-in Read tool. |
| `Write` | Preapproves creating or overwriting files using the built-in Write tool. |
| `Edit` | Preapproves modifying files using the built-in Edit tool. |
| `Grep` | Preapproves built-in content searches. |
| `Glob` | Preapproves file discovery by pattern. |
| `Bash` | Broadly preapproves shell commands. |
| `Bash(git status)` | Matches the exact shell command `git status`. |
| `Bash(pytest *)` | Matches pytest with or without additional arguments. |
| `Bash(python3:*)` | Matches python3 commands with or without additional arguments. |
| `Bash(grep *)` | Preapproves the shell command grep, not the built-in Grep tool. |

`Bash(python3:*)` and `Bash(python3 *)` are equivalent trailing wildcard forms.

## 3. Why Python Can Modify a Database Without the Write Tool

The Write tool is an interface for directly creating or overwriting files. It is not an operating-system-level write permission. Bash can launch programs such as Python, which can themselves perform file and database operations when permitted by the underlying environment.

For example, Claude can run an inline Python program through Bash without creating a separate script file:

```bash
python3 - <<'PY'
from database.db import get_db
from werkzeug.security import generate_password_hash

conn = get_db()
try:
    cursor = conn.execute(
        "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
        ("Rahul Sharma", "rahul.sharma91@example.com",
         generate_password_hash("password123"))
    )
    conn.commit()
    print("User ID:", cursor.lastrowid)
except Exception:
    conn.rollback()
    raise
finally:
    conn.close()
PY
```

The execution flow is:

```text
Custom slash command
    -> Bash tool
    -> Python interpreter
    -> SQLite connection via get_db()
    -> SQL INSERT and COMMIT
    -> Database file updated
```

The example assumes that the users table exists and the email is unique. It does not invoke the built-in Write or Edit tool. SQLite performs the database write internally.

A Python command can also write a regular file:

```bash
python3 -c "open('example.txt', 'w').write('Hello')"
```

## 4. Database Creation Versus Record Insertion

- If the database and users table already exist, an INSERT adds a new user.
- If the database file does not exist, a normal SQLite connection can create it, provided the destination is writable.
- If the users table does not exist, the INSERT fails unless the schema is initialized first.

## 5. Practical Custom Slash Command

Save the following content as `.claude/commands/create-dummy-user.md` within your project:

```markdown
---
description: Create a single dummy user in the database
allowed-tools: Read, Bash(python3:*)
---

Read database/db.py to understand the users table schema and get_db() helper.

Generate and execute an inline Python script through Bash that:

1. Generates a realistic random Pskistani first and last name.
2. Derives a unique email from the name and a random 2–3 digit suffix, using example.com for test data.
3. Hashes the dummy password password123 using werkzeug.security.generate_password_hash.
4. Checks the users table and regenerates the email if it already exists.
5. Inserts exactly one user using get_db(), parameterized SQL, and the existing schema.
6. Uses the schema's created_at default or a consistently formatted current datetime.
7. Commits the transaction, handles errors, and closes the connection.
8. Prints the inserted user's ID, name, and email.

Use a development or test database only. Do not modify source files or expose plaintext passwords in the output. Report errors rather than pretending the insertion succeeded.
```

Invoke it using `/create-dummy-user` in Claude Code.

## 6. Security Considerations

Tool approval is distinct from filesystem and database authorization. Even explicitly disallowing Write and Edit does not make Python read-only if the Bash tool can execute Python with write access.

To enforce genuine read-only access, use appropriate operating-system permissions, sandbox restrictions, or SQLite read-only connections. Prefer narrowly scoped commands and isolated development databases. A broad Python wildcard permits arbitrary Python execution, not just the intended database operation.

## References

- [Claude Code Skills](https://code.claude.com/docs/en/skills)
- [Claude Code Permissions](https://code.claude.com/docs/en/permissions)
