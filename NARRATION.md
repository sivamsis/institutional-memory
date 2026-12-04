# Recall & Revise — 60-second narration

**[0:00] Hook (screen: the DEMO.md pitch line)**
"Every support team has the same problem. The policy changes on Monday, and on Friday someone is still quoting the old one. Our agent, Recall & Revise, remembers the policy, and when the policy changes, it fixes its own memory and shows you what it changed."

**[0:10] Round 1 (screen: answer + new memory file)**
"We ask one question: a customer downgraded 20 days ago, was charged $1,200 extra, and wants a refund. The agent applies the current policy, version 3.1: cash refund, and it needs Dana in Billing to approve. It saves what it learned, with the source, version and date."

**[0:22] Round 2 (screen: answer table, then memory diff)**
"Now Billing publishes version 4.0. We ask the same question. The agent leads with what changed: day 20 is past the 14-day window, so it's credit only, the limit drops to $250, and the approver is now Marcus. Look at the memory diff. It didn't add a second note. It updated the same file, and kept a 'Superseded' line so anyone can see what changed and why."

**[0:40] Round 3 (screen: Unverified section)**
"Then someone forwards a rumor that refunds are going back to cash, no limits. It's unsigned and second-hand. The agent doesn't believe it. It files it under 'Unverified', keeps version 4.0, and says what confirmation it needs. Memory that anyone can overwrite isn't memory you can trust."

**[0:52] Close (screen: 'what have you learned?' output)**
"Ask it what it has learned and it tells you: what it believes, what it retired, and what it's unsure about. Built on Claude Managed Agents with memory stores. We're Recall & Revise."

## Likely judge questions
- **Why not a vector database?** The agent curates a small, dated wiki. It decides what to keep, replace or distrust, instead of retrieving old and new versions side by side.
- **What stops bad updates?** Only signed, versioned documents change policy. Everything else is logged as unverified.
- **Which version applies to charges before 2026-05-15?** The agent flagged this itself and asks Billing. Decide your answer before the demo.
- **Does it approve refunds?** No. It tells the agent who must approve. A real deployment would enforce the limit in code.
