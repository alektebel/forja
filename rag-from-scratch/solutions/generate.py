"""Generation: give the model the retrieved chunks, and keep the source ids.

The prompt lists the sources, one per line, as "[chunk_id] text", then the question. The
model (llm.FakeLLM here) answers with a sentence and the ids it used.

DESIGN DECISION — how much context?
  Every chunk in the prompt costs tokens, and a model reads a long prompt badly (FakeLLM
  reads only its first few sources). CHOSEN: a character budget, filled in rank order; the
  first chunk that does not fit ends the context, so a low-ranked chunk never jumps ahead.

DESIGN DECISION — keep the ids?
  Without them the answer cannot be cited, and a wrong answer cannot be traced back to the
  layer that lost it. CHOSEN: every source keeps its chunk id, into the prompt and out of it.
"""

INSTRUCTION = "Answer from the sources below and cite the source id."      # given


def select_context(ranked_ids, texts, budget):
    """[(id, text)] in rank order while the total characters stay within budget."""
    out, used = [], 0
    for cid in ranked_ids:
        if used + len(texts[cid]) > budget:
            break
        out.append((cid, texts[cid]))
        used += len(texts[cid])
    return out


def build_prompt(question, context):
    """INSTRUCTION, then one line "[id] text" per source, then "Question: " + question, joined by newlines."""
    lines = [INSTRUCTION]
    lines += [f"[{cid}] {text}" for cid, text in context]
    lines.append(f"Question: {question}")
    return "\n".join(lines)


def rag_answer(question, ranked_ids, texts, llm, budget):
    """{"answer", "cites", "context": the ids the model was shown} for one question."""
    context = select_context(ranked_ids, texts, budget)
    reply = llm(build_prompt(question, context))
    return {"answer": reply["text"], "cites": reply["cites"], "context": [cid for cid, _ in context]}
