from hf import generate_response
from groq import Groq
import io, streamlit as st

groq_client = Groq()

SYSTEM_PROMPT = """You are a Math Mastermind. For every math problem:
1) Show step-by-step solution 2) Explain reasoning 3) Give alternate method if possible
4) Verify answer if possible 5) Use proper notation 6) Break complex problems into parts
Format: Problem --> Steps --> **Final Answer** --> Concepts used. Be precise and educational."""

def math_generate(problem: str, level: str, temperature=0.1, max_tokens=1024) -> str:
    prompt = f"{SYSTEM_PROMPT}\n\nMath Problem ({level}) : {problem}"
    return generate_response(prompt, temperature=temperature, max_tokens=max_tokens)

def groq_generate(problem: str, level: str, max_tokens=1024) -> str:
    prompt = f"{SYSTEM_PROMPT}\n\nMath Problem ({level}) : {problem}"
    response = groq_client.chat.completions.create(
        model="llama3-8b-8192",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=max_tokens,
    )
    return response.choices[0].message.content

def export_txt(history):
    txt = "\n\n".join([f"Q{i}: {h['q']}\nHF: {h['a']}\nGroq: {h['groq']}"
                       for i, h in enumerate(history, 1)])
    return io.BytesIO(txt.encode("utf-8"))

def setup_ui():
    st.set_page_config(page_title="🧮 Algebra Ace", layout="centered")
    st.title("🧮 Algebra Ace")
    st.write("Solve any math problem with detailed step-by-step explanations.")

    with st.expander("📌 Examples"):
        st.markdown(
            '- Algebra: "Solve 3x² − 12 = 0"\n'
            '- Sequences: "Find the 10th term of 2, 5, 8, 11…"\n'
            '- Percentage: "20% of 450"\n'
            '- Word problem: "Train travels 60 km/h for 2.5 hours, distance?"'
        )

    st.session_state.setdefault("history", [])
    st.session_state.setdefault("k", 0)
    c1, c2 = st.columns([1, 2])
    if c1.button("🗑️ Clear"):
        st.session_state.history = []; st.rerun()
    if st.session_state.history:
        c2.download_button("📥 Export", export_txt(st.session_state.history),
                           "Algebra_Ace_Solutions.txt", "text/plain")

    with st.form("math_form", clear_on_submit=True):
        q = st.text_area("Enter your math problem:", height=100,
                         placeholder="Example: Solve 3x² − 12 = 0",
                         key=f"q_{st.session_state.k}")
        a, b = st.columns([3, 1])
        solve = a.form_submit_button("🧮 Solve", use_container_width=True)
        level = b.selectbox("Level", ["Basic", "Intermediate", "Advanced"], index=1)

        if solve:
            if not q.strip():
                st.warning("Enter a problem first.")
            else:
                with st.spinner("Solving with both HuggingFace & Groq..."):
                    hf_ans   = math_generate(q.strip(), level)
                    groq_ans = groq_generate(q.strip(), level)

                col_hf, col_groq = st.columns(2)
                col_hf.subheader("🤗 HuggingFace")
                col_hf.markdown(hf_ans)
                col_groq.subheader("⚡ Groq")
                col_groq.markdown(groq_ans)

                st.session_state.history.insert(0, {"q": q.strip(), "a": hf_ans, "groq": groq_ans})
                st.session_state.k += 1

setup_ui()