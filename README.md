# 🧠 Logic Calculator

An interactive **Propositional Logic Evaluator** built with Python and Streamlit. Build logical expressions using an on-screen keypad, generate truth tables, and check for **tautology**, **contradiction**, or **contingency** — plus support for **equivalence checking** and **duality checking** between two expressions.

## 🔗 Live Demo



**Live App:** [https://preposition-logic-evaluator.streamlit.app/]

## ✨ Features

- **Logical Formula Evaluator** – Build an expression with the on-screen keypad and generate a full, color-coded truth table.
- **Equivalence Check** – Compare two expressions side-by-side to see if they are logically equivalent.
- **Duality Check** – Automatically compute the dual of two expressions (swap ∧/∨ and T/F) and check equivalence.
- **Built-in Help Tab** – Reference guide covering logical operators, truth tables, and formula classification.
- **Expression Validation** – Catches unbalanced parentheses, invalid characters, and malformed operator sequences before evaluation.
- **Modern UI** – Glassmorphic, dark-themed interface with custom CSS styling.

## 🧩 Supported Operators

| Symbol | Meaning       |
|:------:|---------------|
| ¬      | Negation      |
| ∧      | Conjunction (AND) |
| ∨      | Disjunction (OR)  |
| →      | Implication   |
| ↔      | Biconditional |
| T / F  | Truth constants |

Variables: any lowercase letter (`p`, `q`, `r`, ... `a`–`o`).

## 🛠️ Tech Stack

- **Python 3.10+**
- **Streamlit** – interactive web UI
- **Pandas** – truth table rendering
- **itertools** – generating all variable combinations

## 📦 Installation

```bash
git clone https://github.com/your-username/logic-calculator.git
cd logic-calculator
pip install -r requirements.txt
```

### requirements.txt
```
streamlit
pandas
```

## ▶️ Usage

```bash
streamlit run app.py
```

Then open the local URL Streamlit provides (usually `http://localhost:8501`).

## 📖 How to Use

1. Select a mode: **Logical Formula Evaluator**, **Equivalence Check**, or **Duality Check**.
2. Use the keypad to build your expression(s) with variables and operators.
3. Click **⌫ CE** to clear the last entered character.
4. Click **🧩 Evaluate Expression** to generate the truth table and result.
5. Check the **Help** tab for a refresher on logical operators and classifications.

## 📁 Project Structure

```
logic-calculator/
├── app.py          # Main Streamlit application
├── style.css        # Custom UI styling
└── README.md
```

## 🎓 Project Background

This tool was developed as part of a Discrete Mathematics project on Propositional Logic, covering truth tables, logical equivalence, and duality — bridging theoretical logic concepts with an interactive, practical application.

## 📄 License

This project is open source and available for educational use.
