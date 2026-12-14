"""Plain local web page for the assistant.  Run:  ./run.sh ui   (streamlit run src/fizz/ui.py)

Same agent.ask() as the command line: no second code path.
"""
from __future__ import annotations

import json
from pathlib import Path

import streamlit as st
import yaml

from fizz import agent

ROOT = Path(__file__).resolve().parents[2]
EXAMPLES = [q["question"] for q in yaml.safe_load((ROOT / "evals" / "golden.yaml").read_text())]

st.set_page_config(page_title="Fizzwell performance assistant", layout="wide")
st.title("Fizzwell performance assistant")
st.caption(f"UK and US, 1 Jul to 30 Sep 2026 · read-only data · model {agent.MODEL} · effort {agent.EFFORT}")

with st.sidebar:
    st.subheader("Brief questions")
    for i, q in enumerate(EXAMPLES, 1):
        if st.button(f"{i}. {q[:70]}{'…' if len(q) > 70 else ''}", key=f"ex{i}", use_container_width=True):
            st.session_state["q"] = q

question = st.text_area("Question", key="q", height=80, placeholder="e.g. What was UK CAC in September 2026?")
go = st.button("Ask", type="primary", disabled=not question.strip())

if go:
    status = st.status("Working…", expanded=True)
    a = agent.ask(question.strip(), on_step=lambda s: status.write(
        f"`{s.tool}` {json.dumps(s.input, ensure_ascii=False)[:200]}" + (" ⚠️" if s.is_error else "")))
    status.update(label=f"Done: {len(a.steps)} tool calls · {a.seconds:.0f}s · ${a.cost_usd:.3f}",
                  state="error" if a.error else "complete", expanded=False)
    st.session_state["last"] = a

a: agent.Answer | None = st.session_state.get("last")
if a:
    if a.error:
        st.error(a.error)
    else:
        d = a.data
        c1, c2 = st.columns(2)
        c1.markdown({"yes": "🟢 **Answerable**", "partial": "🟡 **Partly answerable**",
                     "no": "🔴 **Not answerable from this data**"}[d["answerable"]])
        c2.markdown(("✅ Premise ok" if d["premise_check"].lower().startswith(("ok", "not applicable"))
                     else f"⚠️ Premise: {d['premise_check']}"))
        st.markdown(d["answer"])
        if d["figures"]:
            st.table([{"Figure": f["label"], "Value": agent._fmt(f["value"], f["unit"]),
                       "Period": f["period"], "Market": f["market"]} for f in d["figures"]])
        st.markdown(f"**How it was worked out:** {d['method']}")
        st.markdown(f"**Notes relied on:** {', '.join(d['notes_used']) or 'none'}")
        if d["caveats"]:
            st.warning("\n".join(f"- {c}" for c in d["caveats"]))

        with st.expander("How it worked this out: every tool call"):
            for i, s in enumerate(a.steps, 1):
                st.markdown(f"**{i}. `{s.tool}`** ({s.seconds:.1f}s){' · error' if s.is_error else ''}")
                st.code(json.dumps(s.input, indent=1, ensure_ascii=False), language="json")
                p = s.parsed()
                if isinstance(p, dict) and "sql" in p:
                    st.code(p["sql"], language="sql")
                st.code(s.output[:3000], language="json")
            if a.tool_caveats:
                st.markdown("**Data checks attached by the tools:**")
                st.markdown("\n".join(f"- {c}" for c in a.tool_caveats))
        st.caption(f"Tokens: {a.usage} · cost ${a.cost_usd:.4f}")
