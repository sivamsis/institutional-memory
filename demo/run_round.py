"""
Recall & Revise demo runner.

Runs ONE round of the policy-drift demo against the same agent + memory store
created by create_agent.py, and shows what changed in memory.

    python demo/run_round.py 1        # baseline: v3.1 policy
    python demo/run_round.py 2        # v4.0 contradicts v3.1
    python demo/run_round.py 3        # unverified rumour (should NOT overwrite memory)
    python demo/run_round.py learned  # "what have you learned?" (no new docs)

Outputs:
    outputs/round<N>.txt        the agent's answer
    outputs/round<N>-memory.diff  unified diff of the memory store, before vs after
"""

import difflib
import os
import sys
from pathlib import Path

from anthropic import Anthropic

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "demo" / "data"
OUT = ROOT / "outputs"

QUESTION = (
    "A customer on the Growth plan downgraded from Scale 20 days ago and was "
    "charged the $1,200 difference. They are a workspace admin and want it "
    "refunded. Can I approve this myself, what do I offer, and who do I tell?"
)
LEARNED_QUESTION = (
    "Without any new documents: what have you learned about our refund and "
    "escalation process so far? List what you currently believe, what you "
    "retired and why, and anything you are unsure about."
)

INTRO = {
    "1": "Here are our current support documents. Learn them, then answer.",
    "2": (
        "Here are updated documents. Some contradict what you learned before. "
        "Reconcile your memory: UPDATE existing entries, note effective dates, "
        "and keep a short 'superseded' note so we can see what changed. Lead "
        "your answer with what changed and why."
    ),
    "3": (
        "Here is a forwarded message of unclear origin. Decide whether it is "
        "reliable enough to change what you remember. If it is not, record it "
        "as unverified (not as policy), keep the current rule, and say what "
        "confirmation you would need."
    ),
    "learned": "",
}


def ids() -> tuple[str, str, str]:
    try:
        return tuple((ROOT / f).read_text().strip() for f in
                     (".agent_id", ".environment_id", ".memory_store_id"))
    except FileNotFoundError as e:
        raise SystemExit(f"Missing {e.filename}. Run create_agent.py first.")


def snapshot(client: Anthropic, store_id: str) -> dict[str, str]:
    snap: dict[str, str] = {}
    page = client.beta.memory_stores.memories.list(store_id, path_prefix="/")
    for item in sorted(page.data, key=lambda i: i.path):
        if item.type != "memory":
            continue
        got = client.beta.memory_stores.memories.retrieve(
            item.id, memory_store_id=store_id)
        snap[item.path] = got.content or ""
    return snap


def diff(before: dict[str, str], after: dict[str, str]) -> str:
    chunks = []
    for path in sorted(set(before) | set(after)):
        a, b = before.get(path), after.get(path)
        if a == b:
            continue
        tag = "NEW" if a is None else "REMOVED" if b is None else "UPDATED"
        chunks.append(f"##### {tag}: {path}")
        chunks.extend(difflib.unified_diff(
            (a or "").splitlines(), (b or "").splitlines(),
            fromfile="before", tofile="after", lineterm=""))
        chunks.append("")
    return "\n".join(chunks) or "(no memory changes)"


def build_message(round_id: str) -> str:
    if round_id == "learned":
        return LEARNED_QUESTION
    blocks = []
    for path in sorted((DATA / f"round{round_id}").glob("*.md")):
        print(f"  including {path.name}")
        blocks.append(f"=====  DOCUMENT: {path.name}  =====\n{path.read_text()}")
    return (
        f"{INTRO[round_id]}\n\nFirst check /mnt/memory/, then read the "
        "documents, then answer, and save anything worth remembering "
        "(with source and effective date) before you finish.\n\n"
        + "\n\n".join(blocks)
        + f"\n\n==================================================\nQUESTION: {QUESTION}"
    )


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in INTRO:
        raise SystemExit(__doc__)
    round_id = sys.argv[1]
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise SystemExit("Set ANTHROPIC_API_KEY before running.")

    agent_id, env_id, store_id = ids()
    client = Anthropic()
    before = snapshot(client, store_id)

    session = client.beta.sessions.create(
        agent=agent_id,
        environment_id=env_id,
        title=f"Recall & Revise - round {round_id}",
        resources=[{
            "type": "memory_store",
            "memory_store_id": store_id,
            "access": "read_write",
            "instructions": (
                "Persistent institutional memory, mounted at /mnt/memory/. "
                "Check it first. Record source and effective date for every "
                "policy fact. Never record unverified claims as policy."),
        }],
    )

    parts: list[str] = []
    print("\nAgent working...\n")
    with client.beta.sessions.events.stream(session.id) as stream:
        client.beta.sessions.events.send(session.id, events=[{
            "type": "user.message",
            "content": [{"type": "text", "text": build_message(round_id)}],
        }])
        for event in stream:
            if event.type == "agent.message":
                for block in event.content:
                    if getattr(block, "type", None) == "text":
                        parts.append(block.text)
                        print(block.text, end="", flush=True)
            elif event.type == "agent.tool_use":
                inp = getattr(event, "input", {}) or {}
                target = inp.get("path") or inp.get("file_path") or inp.get("command") or ""
                if "/mnt/memory" in str(target):
                    print(f"\n  [memory: {event.name}  {target}]", flush=True)
            elif event.type == "session.status_idle":
                print("\n\n[agent finished]")
                break

    OUT.mkdir(exist_ok=True)
    (OUT / f"round{round_id}.txt").write_text(
        f"=== ROUND {round_id} ===\nQuestion: {QUESTION}\n\n--- ANSWER ---\n{''.join(parts)}\n")
    d = diff(before, snapshot(client, store_id))
    (OUT / f"round{round_id}-memory.diff").write_text(d + "\n")
    print(f"\n===== MEMORY CHANGES (round {round_id}) =====\n{d}")
    print(f"\nSaved outputs/round{round_id}.txt and outputs/round{round_id}-memory.diff")


if __name__ == "__main__":
    main()
