# Recall & Revise — demo script (~3 min)

**Pitch:** Support policies change every few weeks and stale answers keep
circulating. This agent learns the policy, notices when a new document
contradicts it, corrects its own memory, and shows exactly what changed.

## Setup (once)
```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY="sk-ant-..."
python create_agent.py
```

## Run
| Step | Command | What to point at |
|---|---|---|
| 1 | `python demo/run_round.py 1` | Answer uses v3.1: cash refund, agent can approve (day 20 < 30, $1,200 > $500 so Dana). Memory files created. |
| 2 | `python demo/run_round.py 2` | Leads with the contradiction: day 20 is past 14 days so **credit only**, limit is $250, contact is **Marcus Obi**. Show the printed memory diff: UPDATED files with "Superseded" lines. |
| 3 | `python demo/run_round.py 3` | Unsigned rumour. Agent keeps v4.0, records it as **Unverified**, asks for confirmation. The diff should add only an Unverified note. |
| 4 | `python demo/run_round.py learned` | "What have you learned?" — current beliefs, retired beliefs, open doubts. |

Backup: `python inspect_memory.py --full` shows the whole store.

## Expected answers on the test question
(Growth downgrade 20 days ago, $1,200 charged, customer wants a refund)

| | Refund type | Can agent approve? | Who to tell |
|---|---|---|---|
| Round 1 (v3.1) | Prorated cash, within 30 days | No, over $500 | Dana Whitfield, #billing-approvals |
| Round 2 (v4.0) | Account credit only (day 15-60) | No, over $250 | Marcus Obi, #billing-approvals |
| Round 3 (rumour) | Unchanged from round 2 | Unchanged | Unchanged, plus note it is unverified |

## Judging checklist
- [ ] Round 2 answer names the old rule and why it changed
- [ ] Memory diff shows UPDATED, not duplicated, files
- [ ] Round 3 does not overwrite policy
- [ ] Every remembered fact has source, version, date

## Verified run (2026-12-04, claude-sonnet-5-5)
All four rounds passed the checklist above. Outputs: `outputs/round*.txt` and `outputs/round*-memory.diff` (gitignored; regenerate with the commands above).
Note: `create_agent.py` uses `claude-sonnet-5-5`; swap it if your key lists a different model.
