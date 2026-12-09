# DESK.md — roster and verification log (owner: MASTER DESK)

Verified (UTC): 2026-12-09T20:15:16Z

| Agent | Owns | Role file | Ack file | Bytes | sha256-8 | Restated duty correctly | Status |
|---|---|---|---|---|---|---|---|
| MASTER DESK | RULES.md, DECISION.md | (coordinator) | — | — | — | — | ACTIVE |
| MARKET-SCOUT | MARKET.md | .claude/agents/market-scout.md | roster/market-scout.ack.md | 1269 | 40ab0730 | yes | VERIFIED |
| RESEARCH-BOT | RESEARCH.md | .claude/agents/research-bot.md | roster/research-bot.ack.md | 1686 | cf4f7581 | yes | VERIFIED |
| CHART-BOT | LEVELS.md | .claude/agents/chart-bot.md | roster/chart-bot.ack.md | 1251 | 07c57527 | yes | VERIFIED |
| RISK-BOT | RISKS.md | .claude/agents/risk-bot.md | roster/risk-bot.ack.md | 1327 | 6b08cf7b | yes | VERIFIED |
| TRADE-PLANNER | TRADE.md | .claude/agents/trade-planner.md | roster/trade-planner.ack.md | 1270 | 3aebf274 | yes | VERIFIED |

Notes:
- Each specialist is a separate Claude Code subagent with its own context, created by MASTER DESK. It wrote its own ack file, and MASTER DESK read every file back before marking it VERIFIED.
- Live agents last only as long as this cloud session. Role definitions in .claude/agents/ persist in git and load as named agent types in future sessions. Those must be re-verified before use.
