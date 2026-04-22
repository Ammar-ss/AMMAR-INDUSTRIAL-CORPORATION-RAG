"""
agent.py  |  PaperMind Industrial
─────────────────────────────────────────────────────────────────
Agentic AI assistant for Ammar Industrial Corporation.
Answers queries about product catalogues: prices, code numbers,
sizes, and product categories from brass fittings and related
industrial product catalogues.
"""

import re
from datetime import datetime
from typing import TypedDict, List

from langgraph.graph import StateGraph, END
try:
    from langgraph.checkpoint.memory import MemorySaver
except ImportError:
    from langgraph.checkpoint import MemorySaver

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from sentence_transformers import SentenceTransformer
import chromadb

FAITHFULNESS_THRESHOLD = 0.7
MAX_EVAL_RETRIES       = 2
GROQ_MODEL             = "llama-3.3-70b-versatile"
EMBED_MODEL            = "all-MiniLM-L6-v2"
DB_PATH                = "./papermind_db"
COLLECTION_NAME        = "catalogues"
TOP_K                  = 5


class CatalogueState(TypedDict):
    question    : str
    messages    : List[dict]
    route       : str
    retrieved   : str
    sources     : List[dict]
    tool_result : str
    answer      : str
    faithfulness: float
    eval_retries: int
    user_name   : str


def init_agent(groq_api_key: str):
    llm      = ChatGroq(api_key=groq_api_key, model_name=GROQ_MODEL, temperature=0)
    print("Loading sentence embedder…")
    embedder = SentenceTransformer(EMBED_MODEL)

    client     = chromadb.PersistentClient(path=DB_PATH)
    collection = client.get_or_create_collection(COLLECTION_NAME)
    doc_count  = collection.count()
    print(f"Connected to ChromaDB — {doc_count} catalogue pages indexed ✓")

    if doc_count == 0:
        print("\n⚠  WARNING: Database is empty. Run python ingest.py first.\n")

    # ── Node 1: memory ────────────────────────────────────────────────────────
    def memory_node(state: CatalogueState) -> dict:
        msgs = list(state.get("messages", []))
        msgs.append({"role": "user", "content": state["question"]})
        msgs = msgs[-6:]

        user_name = state.get("user_name", "")
        q_lower   = state["question"].lower()
        for trigger in ("my name is ", "i am "):
            if trigger in q_lower:
                try:
                    raw       = q_lower.split(trigger)[-1].strip()
                    user_name = raw.split()[0].capitalize()
                except Exception:
                    pass
                break

        return {"messages": msgs, "user_name": user_name, "eval_retries": 0}

    # ── Node 2: router ────────────────────────────────────────────────────────
    def router_node(state: CatalogueState) -> dict:
        history_text = "\n".join(
            f"{m['role']}: {m['content']}"
            for m in state.get("messages", [])[-4:]
        )
        prompt = (
            "You are a router for an industrial product catalogue assistant.\n\n"
            "Choose exactly ONE route:\n"
            "- retrieve   : question is about products, prices, code numbers, sizes, "
            "availability, specifications, fittings, valves, hoses, gas parts, "
            "ball valves, grease nipples, compressor parts, tube fittings, "
            "or any product from the catalogues\n"
            "- tool       : question asks for today's date, current time, "
            "or a simple arithmetic calculation\n"
            "- memory_only: greetings, small talk, thanks, or does not need a product lookup\n\n"
            f"History:\n{history_text}\n\n"
            f"Question: {state['question']}\n\n"
            "Reply with ONE word: retrieve, tool, or memory_only"
        )
        response = llm.invoke([HumanMessage(content=prompt)])
        route    = response.content.strip().lower().split()[0]
        if route not in ("retrieve", "tool", "memory_only"):
            route = "retrieve"
        return {"route": route}

    # ── Node 3: retrieval ─────────────────────────────────────────────────────
    def retrieval_node(state: CatalogueState) -> dict:
        query_emb = embedder.encode([state["question"]]).tolist()
        n         = min(TOP_K, max(collection.count(), 1))
        results   = collection.query(query_embeddings=query_emb, n_results=n)

        chunks  = results["documents"][0]
        metas   = results["metadatas"][0]
        sources = [
            {"source": m.get("source", "Unknown"), "page": m.get("page", "?")}
            for m in metas
        ]

        context_parts = []
        for chunk, meta in zip(chunks, metas):
            src  = meta.get("source", "Unknown")
            page = meta.get("page", "?")
            context_parts.append(f"[Source: {src}, Page {page}]\n{chunk}")

        context = "\n\n---\n\n".join(context_parts)
        return {"retrieved": context, "sources": sources}

    # ── Node 4: skip ──────────────────────────────────────────────────────────
    def skip_retrieval_node(state: CatalogueState) -> dict:
        return {"retrieved": "", "sources": []}

    # ── Node 5: tool ──────────────────────────────────────────────────────────
    def tool_node(state: CatalogueState) -> dict:
        try:
            q   = state["question"].lower()
            now = datetime.now()
            if any(w in q for w in ("date", "today", "day")):
                result = f"Today is {now.strftime('%A, %B %d, %Y')}."
            elif any(w in q for w in ("time", "clock", "hour", "minute")):
                result = f"The current time is {now.strftime('%I:%M %p')}."
            else:
                nums = [float(x) for x in re.findall(r"\d+\.?\d*", q)]
                orig = state["question"]
                if len(nums) >= 2:
                    a, b = nums[0], nums[1]
                    if   "plus"    in q or "+" in orig: result = f"Result: {a + b}"
                    elif "minus"   in q or "-" in orig: result = f"Result: {a - b}"
                    elif "times"   in q or "*" in orig: result = f"Result: {a * b}"
                    elif "divided" in q or "/" in orig:
                        result = f"Result: {a / b}" if b != 0 else "Cannot divide by zero."
                    else:
                        result = f"Today is {now.strftime('%A, %B %d, %Y')} at {now.strftime('%I:%M %p')}."
                else:
                    result = f"Today is {now.strftime('%A, %B %d, %Y')} at {now.strftime('%I:%M %p')}."
        except Exception as exc:
            result = f"Tool error: {exc}"
        return {"tool_result": result}

    # ── Node 6: answer ────────────────────────────────────────────────────────
    def answer_node(state: CatalogueState) -> dict:
        user_name   = state.get("user_name", "")
        name_clause = f" The user's name is {user_name}." if user_name else ""
        retries     = state.get("eval_retries", 0)
        retry_note  = (
            "\n\nIMPORTANT: Previous answer scored below faithfulness threshold. "
            "Use ONLY what is explicitly stated in the context."
        ) if retries > 0 else ""

        history_text = "\n".join(
            f"{m['role']}: {m['content']}"
            for m in state.get("messages", [])[-4:]
        )
        context_block = ""
        if state.get("retrieved"):
            context_block += f"\n\nPRODUCT CATALOGUE CONTEXT:\n{state['retrieved']}"
        if state.get("tool_result"):
            context_block += f"\n\nTOOL RESULT:\n{state['tool_result']}"

        system = (
            f"You are PaperMind, the product catalogue assistant for Ammar Industrial "
            f"Corporation, Kolkata — authorized dealer of brass fittings, pneumatic, "
            f"hydraulic, and industrial products.{name_clause}\n\n"
            "STRICT OUTPUT FORMAT RULES:\n\n"
            "When you find ONE product, respond in EXACTLY this format (one field per line):\n"
            "Code No: <value>\n"
            "Product: <product name>\n"
            "Category: <section name e.g. Brass Compression Fittings>\n"
            "Size: <size value>\n"
            "Standard Pack: <qty>\n"
            "Rate: ₹<price>\n"
            "Source: <filename>, Page <number>\n\n"
            "When you find MULTIPLE matching products (e.g. same product in different sizes), "
            "repeat the block for each one, separated by a blank line.\n\n"
            "For date or calculation questions use the TOOL RESULT and reply in ONE plain sentence.\n\n"
            "For greetings reply warmly in ONE sentence.\n\n"
            "If the product is NOT in the context, reply with EXACTLY:\n"
            "Not found: <product name> was not found in the available catalogues. "
            "Please contact us at +91 79806 84655.\n\n"
            "NEVER add extra explanation. NEVER fabricate prices or codes. "
            "ONLY use data from the PRODUCT CATALOGUE CONTEXT."
            f"{retry_note}"
        )

        msgs_to_llm = [
            SystemMessage(content=system),
            HumanMessage(content=(
                f"Conversation so far:\n{history_text}"
                f"{context_block}\n\n"
                f"Question: {state['question']}"
            ))
        ]
        response = llm.invoke(msgs_to_llm)
        return {"answer": response.content.strip()}

    # ── Node 7: eval ──────────────────────────────────────────────────────────
    def eval_node(state: CatalogueState) -> dict:
        if not state.get("retrieved"):
            return {"faithfulness": 1.0, "eval_retries": state.get("eval_retries", 0)}

        prompt = (
            "Rate faithfulness of the ANSWER (0.0 to 1.0).\n\n"
            "Faithfulness = answer uses ONLY information from CONTEXT "
            "without inventing product codes, prices, or specifications.\n\n"
            f"CONTEXT:\n{state['retrieved'][:2000]}\n\n"
            f"ANSWER:\n{state['answer']}\n\n"
            "Reply with ONE decimal number only."
        )
        try:
            resp  = llm.invoke([HumanMessage(content=prompt)])
            score = float(resp.content.strip().split()[0])
            score = max(0.0, min(1.0, score))
        except Exception:
            score = 1.0

        return {"faithfulness": score, "eval_retries": state.get("eval_retries", 0) + 1}

    # ── Node 8: save ──────────────────────────────────────────────────────────
    def save_node(state: CatalogueState) -> dict:
        msgs = list(state.get("messages", []))
        msgs.append({"role": "assistant", "content": state["answer"]})
        return {"messages": msgs}

    # ── Routing ───────────────────────────────────────────────────────────────
    def route_decision(state: CatalogueState) -> str:
        r = state.get("route", "retrieve")
        if r == "tool":        return "tool"
        if r == "memory_only": return "skip"
        return "retrieve"

    def eval_decision(state: CatalogueState) -> str:
        if (state.get("faithfulness", 1.0) < FAITHFULNESS_THRESHOLD
                and state.get("eval_retries", 0) < MAX_EVAL_RETRIES):
            return "answer"
        return "save"

    # ── Build graph ───────────────────────────────────────────────────────────
    graph = StateGraph(CatalogueState)

    graph.add_node("memory",   memory_node)
    graph.add_node("router",   router_node)
    graph.add_node("retrieve", retrieval_node)
    graph.add_node("skip",     skip_retrieval_node)
    graph.add_node("tool",     tool_node)
    graph.add_node("answer",   answer_node)
    graph.add_node("eval",     eval_node)
    graph.add_node("save",     save_node)

    graph.set_entry_point("memory")
    graph.add_edge("memory", "router")
    graph.add_conditional_edges(
        "router", route_decision,
        {"retrieve": "retrieve", "skip": "skip", "tool": "tool"}
    )
    graph.add_edge("retrieve", "answer")
    graph.add_edge("skip",     "answer")
    graph.add_edge("tool",     "answer")
    graph.add_edge("answer",   "eval")
    graph.add_conditional_edges(
        "eval", eval_decision,
        {"answer": "answer", "save": "save"}
    )
    graph.add_edge("save", END)

    app = graph.compile(checkpointer=MemorySaver())
    print("Graph compiled successfully ✓")
    return app
