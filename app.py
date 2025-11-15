import streamlit as st
import itertools
import pandas as pd

st.set_page_config(page_title="Logic Calculator", page_icon="🧠", layout="centered")

# --- LINK EXTERNAL CSS FILE ---
with open("style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# --- HEADER ---
st.markdown("""
    <div style='text-align:center;'>
        <h2 style= 'color : #90caf9;'>Logic Calculator</h2>
        <p style='font-size:16px; color: #CCCCCC; margin-top:-10px;'>
            Build, evaluate, and understand logical expressions using truth tables 🧩
        </p>
    </div>
""", unsafe_allow_html=True)
st.markdown('---')

# --- RADIO OPTIONS ---
mode = st.radio(
    "Select Mode:",
    ["Logical Formula Evaluator", "Equivalence Check", "Duality Check"],
    horizontal=True
)
st.markdown("---")

# --- SESSION STATE INITIALIZATION ---
if "expr" not in st.session_state:
    st.session_state.expr = ""
if "expr_stack" not in st.session_state:
    st.session_state.expr_stack = []
if "expr1" not in st.session_state:
    st.session_state.expr1 = ""
if "expr1_stack" not in st.session_state:
    st.session_state.expr1_stack = []
if "expr2" not in st.session_state:
    st.session_state.expr2 = ""
if "expr2_stack" not in st.session_state:
    st.session_state.expr2_stack = []


# --- HELPER FUNCTIONS ---
def convert_expr(expression):
    e = expression.replace("¬", " not ")
    e = e.replace("∧", " and ")
    e = e.replace("∨", " or ")
    e = e.replace("→", " <= ")
    e = e.replace("↔", " == ")
    e = e.replace("T", "True")
    e = e.replace("F", "False")
    return e

def generate_truth_table(expression):
    variables = sorted(set([ch for ch in expression if ch.isalpha()]))
    results = []
    data = []
    for values in itertools.product([False, True], repeat=len(variables)):
        env = dict(zip(variables, values))
        try:
            result = eval(convert_expr(expression), {}, env)
        except Exception:
            result = "Error"
        formatted_row = {var: "T" if val else "F" for var, val in env.items()}
        formatted_row["Result"] = "T" if result is True else ("F" if result is False else "Error")
        data.append(formatted_row)
        results.append(result)
    df = pd.DataFrame(data)
    # color styling for truth table
    df = df.style.map(lambda x: 'color: limegreen; font-weight:bold;' if x == 'T'
                      else ('color: red; font-weight:bold;' if x == 'F' else 'color: gray;'))
    return df, results

def get_debug_explanation(results):
    if all(results):
        return "🟢 **Tautology:** The formula is always True regardless of variable values."
    elif not any(results):
        return "🔴 **Contradiction:** The formula is always False regardless of variable values."
    else:
        return "⚪ **Contingency:** The formula is sometimes True and sometimes False."

def make_dual(expr):
    dual = expr.replace("∧", "TEMP").replace("∨", "∧").replace("TEMP", "∨")
    dual = dual.replace("T", "TEMP").replace("F", "T").replace("TEMP", "F")
    return dual

def keypad(expr_key):
    """Generic keypad for either expression 1 or 2."""
    stack_key = f"{expr_key}_stack"

    # initialize session state
    if expr_key not in st.session_state:
        st.session_state[expr_key] = ""
    if stack_key not in st.session_state:
        st.session_state[stack_key] = []

    op_col, var_col = st.columns([1, 2])
    operators = ["¬", "∧", "∨", "→", "↔", "(", ")", "T", "F"]
    variables = list("pqrstuvwxyzabcdefghijklmno")

    with op_col:
        st.markdown("<div class='section-title'>Operators</div>", unsafe_allow_html=True)
        cols = st.columns(3)
        for i, op in enumerate(operators):
            with cols[i % 3]:
                if st.button(op, key=f"{expr_key}_op_{op}"):
                    st.session_state[stack_key].append(op)
                    st.session_state[expr_key] = "".join(st.session_state[stack_key])
                    st.rerun()

    with var_col:
        st.markdown("<div class='section-title'>Variables</div>", unsafe_allow_html=True)
        cols = st.columns(8)
        for i, var in enumerate(variables):
            with cols[i % 8]:
                if st.button(var, key=f"{expr_key}_var_{var}"):
                    st.session_state[stack_key].append(var)
                    st.session_state[expr_key] = "".join(st.session_state[stack_key])
                    st.rerun()


def clear_last(expr_key):
    """Clear last character for a specific expression."""
    stack_key = f"{expr_key}_stack"
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        st.empty()
    with col2:
        if st.button(f"⌫ CE ({expr_key})", use_container_width=True, key=f"{expr_key}_clear"):
            if st.session_state.get(stack_key):
                st.session_state[stack_key].pop()
                st.session_state[expr_key] = "".join(st.session_state[stack_key])
            st.rerun()
    with col3:
        st.empty()

def validate_expression(expr):
    expr = expr.strip()
    if not expr:
        return "Expression is empty."

    allowed = set("¬∧∨→↔()TFpqrstuvwxyzabcdefghijklmno ")
    for ch in expr:
        if ch not in allowed:
            return f"Invalid character: `{ch}`"

    # Check balanced parentheses
    stack = []
    for i, ch in enumerate(expr):
        if ch == '(':
            stack.append(i)
        elif ch == ')':
            if not stack:
                return "Unbalanced parentheses: Extra closing bracket."
            stack.pop()
    if stack:
        return "Unbalanced parentheses: Missing closing bracket."

    # Tokenize for structural validation
    tokens = []
    temp = ""
    for ch in expr:
        if ch.isalpha() or ch in "TF":
            temp += ch
        else:
            if temp:
                tokens.append(temp)
                temp = ""
            if ch.strip():
                tokens.append(ch)
    if temp:
        tokens.append(temp)

    # Check for invalid sequences
    operators = {"∧", "∨", "→", "↔"}
    binary_ops = {"∧", "∨", "→", "↔"}

    for i in range(len(tokens)):
        t = tokens[i]
        prev = tokens[i - 1] if i > 0 else None
        nxt = tokens[i + 1] if i < len(tokens) - 1 else None

        # no two consecutive variables (like p q)
        if t.isalpha() and nxt and nxt.isalpha():
            return f"Two consecutive variables found: `{t}{nxt}`"

        # binary operator cannot start or end expression
        if t in binary_ops:
            if i == 0 or i == len(tokens) - 1:
                return f"Expression cannot start or end with `{t}`"
            if prev in binary_ops or (prev == "¬" and nxt in binary_ops):
                return f"Invalid operator sequence around `{t}`"

        # negation must be followed by variable or '('
        if t == "¬":
            if nxt is None or (not nxt.isalpha() and nxt not in ("(", "T", "F", "¬")):
                return f"Invalid negation placement near `{t}`"

    return None  # no errors found


# --- EXPRESSION DISPLAY ---
if mode == "Logical Formula Evaluator":
    st.markdown("### Expression:")
    st.markdown(f"<div class='exp-box'>{st.session_state.expr}</div>", unsafe_allow_html=True)
    clear_last("expr")
    keypad("expr")


    
    
else:
    # Two expression inputs for equivalence/duality modes
    st.markdown("### Expression 1:")
    st.markdown(f"<div class='exp-box'>{st.session_state.expr1}</div>", unsafe_allow_html=True)
    clear_last("expr1")
    keypad("expr1")

    st.markdown("### Expression 2:")
    st.markdown(f"<div class='exp-box'>{st.session_state.expr2}</div>", unsafe_allow_html=True)
    clear_last("expr2")
    keypad("expr2")



# --- RESULT + HELP TABS ---
tab1, tab2 = st.tabs(["Result", "Help"])

with tab1:
    if st.button("🧩 Evaluate Expression", use_container_width=True):
        if mode == "Logical Formula Evaluator":
            expr = st.session_state.expr.strip()
            if not expr:
                st.warning("Enter an expression using the buttons first.")
            else:
                error = validate_expression(expr)
                if error:
                    st.error(f"❌ Invalid Expression: {error}")
                else:
                    df, results = generate_truth_table(expr)
                    st.markdown(f"### Expression: `{expr}`")
                    st.dataframe(df, use_container_width=True)
                    st.markdown(get_debug_explanation(results))


        elif mode == "Equivalence Check":
            expr1 = st.session_state.expr1.strip()
            expr2 = st.session_state.expr2.strip()
            if not expr1 or not expr2:
                st.warning("Please enter both expressions.")
            else:
                error = validate_expression(expr1) or validate_expression(expr2)
                if error:
                    st.error(f"❌ Invalid Expression: {error}")
                else:
                    st.markdown(f"### Equivalence Check: `{expr1}` ≡ `{expr2}`")
                    df1, r1 = generate_truth_table(expr1)
                    df2, r2 = generate_truth_table(expr2)
                    c1, c2 = st.columns(2)
                    with c1:
                        st.markdown(f"**Expression 1:** `{expr1}`")
                        st.dataframe(df1, use_container_width=True)
                    with c2:
                        st.markdown(f"**Expression 2:** `{expr2}`")
                        st.dataframe(df2, use_container_width=True)
                    if r1 == r2:
                        st.success("✅ The expressions are **logically equivalent** (`≡`).")
                    else:
                        st.error("❌ The expressions are **not equivalent**.")

        elif mode == "Duality Check":
            expr1 = st.session_state.expr1.strip()
            expr2 = st.session_state.expr2.strip()

            if not expr1 or not expr2:
                st.warning("Please enter both expressions.")
            else:
                error = validate_expression(expr1) or validate_expression(expr2)
                if error:
                    st.error(f"❌ Invalid Expression: {error}")
                else:
                    dual1 = make_dual(expr1)
                    dual2 = make_dual(expr2)
                    
                    st.markdown(f"**Expression 1\t Given:**`{expr1}`\t**Dual:** `{dual1}`  \n**Expression 2\t Given:**`{expr2}`\t**Dual:** `{dual2}`")
                    st.markdown(f"### Dual Equivalence Check : `{dual1}` ≡ `{dual2}`")
                    df1, r1 = generate_truth_table(dual1)
                    df2, r2 = generate_truth_table(dual2)

                    c1, c2 = st.columns(2)
                    with c1:
                        st.markdown(f"#### Dual of Expression 1")
                        st.dataframe(df1, use_container_width=True)
                    with c2:
                        st.markdown(f"#### Dual of Expression 2")
                        st.dataframe(df2, use_container_width=True)

                    if r1 == r2:
                        st.success("✅ The **duals of both expressions** are logically equivalent (`≡`).")
                    else:
                        st.error("❌ The **duals of the two expressions** are not equivalent.")



with tab2:
    st.markdown("""
    ### 🧠 Understanding Logic & Results

    **What is a Logical Expression?**

    A <b>logical expression</b> is a combination of variables (like `p`, `q`, `r`) and logical operators 
    (`¬`, `∧`, `∨`, `→`, `↔`) Each expression can be **True (T)** or **False (F)** depending on the values of its variables.  
    These expressions form the foundation of propositional logic, helping us reason about truth and validity in statements.
    Example: `(p ∧ q)` means both `p` and `q` must be true for the result to be true.

    ---

    ### Logical Operators & Their Meanings

    **1. Negation (¬p):**  
    Reverses the truth value.  
    | p | ¬p |
    |:-:|:-:|
    | T | F |
    | F | T |

    **2. Conjunction (p ∧ q):**  
    True only if *both* `p` and `q` are True.  
    | p | q | p ∧ q |
    |:-:|:-:|:-:|
    | T | T | T |
    | T | F | F |
    | F | T | F |
    | F | F | F |

    **3. Disjunction (p ∨ q):**  
    True if *either* `p` or `q` is True.  
    | p | q | p ∨ q |
    |:-:|:-:|:-:|
    | T | T | T |
    | T | F | T |
    | F | T | T |
    | F | F | F |

    **4. Implication (p → q):**  
    "If p then q." False only when `p` is True and `q` is False.  
    | p | q | p → q |
    |:-:|:-:|:-:|
    | T | T | T |
    | T | F | F |
    | F | T | T |
    | F | F | T |

    **5. Biconditional (p ↔ q):**  
    True when `p` and `q` have the same truth value.  
    | p | q | p ↔ q |
    |:-:|:-:|:-:|
    | T | T | T |
    | T | F | F |
    | F | T | F |
    | F | F | T |

    **6. Exclusive OR (p ⊕ q):**  
    True when *exactly one* of `p` or `q` is True.  
    | p | q | p ⊕ q |
    |:-:|:-:|:-:|
    | T | T | F |
    | T | F | T |
    | F | T | T |
    | F | F | F |

    ---

    ### 📊 Expression Behavior Types

    **Truth Table:**  
    A truth table lists all possible combinations of variable truth values and the resulting truth value of the expression.

    ---

    **🟢 Tautology – Always True**  
    Example: `(p ∨ ¬p)`  
    | p | ¬p | (p ∨ ¬p) |
    |:-:|:-:|:-:|
    | T | F | T |
    | F | T | T |
    **Always True → Tautology**

    ---

    **🔴 Contradiction – Always False**  
    Example: `(p ∧ ¬p)`  
    | p | ¬p | (p ∧ ¬p) |
    |:-:|:-:|:-:|
    | T | F | F |
    | F | T | F |
    **Always False → Contradiction**

    ---

    **⚪ Contingency – Sometimes True, Sometimes False**  
    Example: `(p ∧ q)`  
    | p | q | (p ∧ q) |
    |:-:|:-:|:-:|
    | T | T | T |
    | T | F | F |
    | F | T | F |
    | F | F | F |
    **Mixed Results → Contingency**

    ---

    Use this table to explore how different logical structures behave — whether they express universal truth, impossible contradiction, or conditional truth.
""", unsafe_allow_html=True)
