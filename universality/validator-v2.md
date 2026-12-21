# Cross-model validator pass (v2)

What: after the Grok agent scored the 20 v2 cards (pie assess, actor agent), a second model (Claude, run by PIE) scored the same 60 parts (actor validator) from the card contents. The validator had not seen the agent's scores. It had read the problem statements and card facts, so this is independent scoring, not a blind study.

Result: 37 of 60 part-scores identical, 57 of 60 within one point, 3 of 60 differ by two or more.

Disagreements of 2 or more (the case the tool surfaces to the human instead of averaging):
- U16 information: agent 4, validator 2. The decision turns on a criterion the card does not contain; the validator judged the unknown more damaging.
- U17 perception: agent 2, validator 4. A written decision of the feature name is a clear, checkable end state; the validator judged the goal stronger.
- U18 perception: agent 2, validator 4. Same pattern: headcount and rain plan written down is concrete.

Pattern worth noting: the agent was harsher on perception for cards that state a goal but no non-goals, and gentler on information. Two models agreeing within one point on 95% of parts supports the judgment layer as repeatable, not as correct: both scorers are language models reading the same text.

Limits: one validator run, one scorer family per role, PIE (the validator) also authored the tool's method, and the 20 problems are short invented statements, not real cases.

