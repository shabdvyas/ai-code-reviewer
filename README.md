# AI Code Reviewer

![Python](https://img.shields.io/badge/Python-3.x-blue.svg)

Review Python code with the ast module — docstrings, naming, long functions, complexity, style — with a score out of 100.

## Features

- AST-based analysis (no external dependencies)
- Checks: missing docstrings, naming conventions, long lines
- Long-function, too-many-arguments and complexity warnings
- Bare-except and wildcard-import detection
- Score out of 100 with line-by-line issue list
- Review any .py file from the command line
- Pure Python standard library — no installation needed

## How to Run

```bash
python3 ai_code_reviewer.py

# Review your own file:
python3 ai_code_reviewer.py your_file.py
```

Running it plainly prints a full demo — no input required.

## Author

**Shabd Vyas — AI Engineer**

- Website: https://shabdvyas.in
- LinkedIn: https://www.linkedin.com/in/shabdvyas
- GitHub: https://github.com/shabdvyas
