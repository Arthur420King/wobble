# Universality results (v2)

v2 discriminates more than v1 and still does not discriminate well.

Perception is the weakest part on 14 of 20 cards. Information is weakest on 6. Energy is weakest on 0. Six distinct moves appear, against three in v1, when perception was weakest on all 20 and the only moves were `name non-goals`, `sharpen the goal`, and `make the success test measurable`. Energy's final score is below 5 on all 20 cards. In v1 it was 5 on all 20. The lower energy score never becomes the move.

The sensible-move count is 6 yes, 10 partly, and 4 no. v1 was 5 yes, 7 partly, and 8 no. Four grades changed: U03, U06, and U10 from no to partly, and U19 from no to yes. The other 16 grades are unchanged. The one move that names the advisor's question is U19, `answer unknown U2`. Five cards are told to address an assessment, which points at a judgment and does not name the unknown that judgment cited.

The fit of the three parts is the same as v1, because the filings are the same substance. Across 60 part grades that is 40 CLEAN, 18 STRAINED, and 2 FAILED. The new scores answer a different question from the fit grades. A CLEAN energy home can still score 3 when the agent judges the action weak.

## Comparison with v1

| | v1 | v2 |
| --- | --- | --- |
| distinct weakest parts | 1 (perception on 20/20) | 2 (perception 14, information 6, energy 0) |
| distinct moves | 3 | 6 |
| energy final score below 5 | 0 cards | 20 cards |
| sensible move | 5 yes, 7 partly, 8 no | 6 yes, 10 partly, 4 no |

Energy finals in v2: 4 on 12 cards, 3 on 7 cards, and 2 on U09. No card scored 5, 1, or 0. Those 12 scores of 4 are a checklist cap or a modest assessment. They do not make energy the move. U03, U07, U13, and U15 name a resource, so their energy checklist can be 5. The agent still scored them 4, 3, 4, and 3. The final is the minimum, so those land at 4, 3, 4, and 3, and perception or information is lower still.

Moves in v2:

| move | cards | sensible grades |
| --- | --- | --- |
| `add sourced facts` | U01 | U01 no |
| `sharpen the goal` | U02, U04, U07, U09, U11, U13, U14, U15, U20 | U02 yes, U04 partly, U07 yes, U09 partly, U11 yes, U13 yes, U14 yes, U15 partly, U20 no |
| `address the information assessment` | U03, U05, U06, U10 | U03 partly, U05 partly, U06 partly, U10 partly |
| `make the success test measurable` | U08, U16, U17, U18 | U08 no, U16 no, U17 partly, U18 partly |
| `address the perception assessment` | U12 | U12 partly |
| `answer unknown U2` | U19 | U19 yes |

What the diagnosis fix changed on these cards, and what it did not:

- Number words now count. U05 (`one`), U12 (`three`), and U19 (`one`) no longer fail measurability. Their v1 moves were `make the success test measurable`. Their v2 moves are an assessment fallback, an assessment fallback, and `answer unknown U2`.
- An agent score can pull a part below a passing checklist. That is why information is weakest on U03, U05, U06, and U10, and why U09's energy final is 2 rather than 5.
- A blocking unknown becomes the move only when that part is weakest and the earlier checklist failures are clear. That happened once, on U19. On U01 the earlier failure is `three-facts`, so the move is `add sourced facts`. On U08, U16, U17, and U20 the blocking unknown sits on a part that is not the weakest.
- An empty goal still scores 0 or 1. No honest information or energy score in this set went that low except U09's information at 1, which still loses to perception at 0. The nine cards with no stated end still get `sharpen the goal`: U02, U04, U07, U09, U11, U13, U14, U15, and U20.
- `run the next action` did not appear. It requires every final score to be 5. No card got there. U12's three finals are 4, and the tie breaks to perception.

## Method

Each card was filled with `python3 -m pie --root universality/cards-v2 --actor agent`. Facts use source `problem statement` and the filing date 2026-12-21, the day the statement was entered, not a date inside the scenario. Confidence is high on unqualified sentences and medium on `about`, `most`, and `keeps`. The goals, facts, unknowns, constraints, resources, options, and next actions are the v1 filings. No fact was invented to reach three. No contradiction was added. Number words were not rewritten as digits. Every cost is $0.

An unknown was marked `--blocking` only when its answer would change which option a careful person selects, and the chosen next action does not itself collect that answer. Goal forks, the duty question, the worth-it criterion, the reduction rule, and who may close a decision met that test. An unknown the next action collects, such as U03's slow part of the script or U20's check that the kiln is off, was left non-blocking. U09's referent questions were left non-blocking so the card would not treat a non-denoting sentence as a real question.

Blocking unknowns: U02 U1, U04 U3, U07 U2, U08 U3, U11 U1, U13 U1, U14 U3, U15 U2, U16 U1, U17 U2, U18 U2, U19 U2, U20 U3.

After the card was filled, one `pie assess` was recorded for each part, actor `agent`, with a score, a why, and cites that exist on the card. The score is what the evidence supports. A stated goal with no non-goal in the sentence scored 4, not 5. No goal scored 0 or 1. A decision whose criterion is missing scored 2 or 3. A material unknown scored information 2 or 3 even when the facts are faithful. Energy scored 4 when the next action is the advisor's step and a means or a permission is unnamed, 3 when assent, capacity, permission, irreversibility, or a live hazard has no field, and 2 when the options only comment on the sentence. No part was given 5.

Diagnose and lint were then run once per card. The final score is the minimum of the checklist and that agent score. The assessment cannot raise the checklist. U16 is the clear case: the agent scored perception 3 and the checklist scored it 2, so the final is 2. No validator assessment was recorded. The task asked for the agent actor. `assessment-disagreement` was not exercised.

CLEAN means the part had a natural home for something the sentence contains. STRAINED means the content could be forced in or something important was lost. FAILED means the part has no meaningful home. The sensible-move grade is about the diagnose move. Yes means a human advisor would give that instruction or it names the question they would ask. Partly means the right family, with the question or the second actor missing. No means the instruction points at the wrong work.

## Fit

| id | domain | perception | information | energy |
| --- | --- | --- | --- | --- |
| U01 | personal | CLEAN | CLEAN | CLEAN |
| U02 | financial | STRAINED | CLEAN | CLEAN |
| U03 | technical | CLEAN | CLEAN | CLEAN |
| U04 | social | STRAINED | CLEAN | STRAINED |
| U05 | health | CLEAN | CLEAN | CLEAN |
| U06 | civic | CLEAN | CLEAN | CLEAN |
| U07 | creative | STRAINED | CLEAN | STRAINED |
| U08 | ethical | STRAINED | CLEAN | STRAINED |
| U09 | ill-posed | FAILED | STRAINED | FAILED |
| U10 | education | CLEAN | CLEAN | CLEAN |
| U11 | operations | STRAINED | CLEAN | CLEAN |
| U12 | housing | CLEAN | CLEAN | CLEAN |
| U13 | environment | STRAINED | CLEAN | CLEAN |
| U14 | product | STRAINED | CLEAN | CLEAN |
| U15 | time | STRAINED | CLEAN | STRAINED |
| U16 | career | CLEAN | CLEAN | CLEAN |
| U17 | communication | STRAINED | CLEAN | CLEAN |
| U18 | logistics | STRAINED | CLEAN | CLEAN |
| U19 | measurement | CLEAN | STRAINED | CLEAN |
| U20 | safety | STRAINED | CLEAN | STRAINED |

| part | CLEAN | STRAINED | FAILED |
| --- | --- | --- | --- |
| perception | 8 | 11 | 1 |
| information | 18 | 2 | 0 |
| energy | 14 | 5 | 1 |

Sensible move: yes 6, partly 10, no 4.

## Scores and moves

The triple is the final score, checklist then agent in the notes under each problem. Lint exit 0: U01, U03, U05, U06, U10, U12, U19. The other 13 exit 1 with `unmeasurable-success-test`. U18 also warns `next-action-needs-approval`.

| id | final P/I/E | weakest | move | sensible |
| --- | --- | --- | --- | --- |
| U01 | 4/3/4 | information | add sourced facts | no |
| U02 | 1/3/4 | perception | sharpen the goal | yes |
| U03 | 4/3/4 | information | address the information assessment | partly |
| U04 | 1/4/3 | perception | sharpen the goal | partly |
| U05 | 4/3/4 | information | address the information assessment | partly |
| U06 | 4/3/3 | information | address the information assessment | partly |
| U07 | 0/3/3 | perception | sharpen the goal | yes |
| U08 | 2/3/3 | perception | make the success test measurable | no |
| U09 | 0/1/2 | perception | sharpen the goal | partly |
| U10 | 4/3/4 | information | address the information assessment | partly |
| U11 | 1/4/4 | perception | sharpen the goal | yes |
| U12 | 4/4/4 | perception | address the perception assessment | partly |
| U13 | 1/3/4 | perception | sharpen the goal | yes |
| U14 | 1/3/4 | perception | sharpen the goal | yes |
| U15 | 1/3/3 | perception | sharpen the goal | partly |
| U16 | 2/4/4 | perception | make the success test measurable | no |
| U17 | 2/3/3 | perception | make the success test measurable | partly |
| U18 | 2/4/4 | perception | make the success test measurable | partly |
| U19 | 3/2/4 | information | answer unknown U2 | yes |
| U20 | 1/3/3 | perception | sharpen the goal | no |

## Per problem

### U01 personal

Statement: A commuter wants to catch the 8:10 bus but leaves the house about five minutes late on most weekdays.

Card `u01-catch-the-8-10-bus`. Final perception 4, information 3, energy 4. Checklist 4/4/4. Agent 4/3/4. Weakest information. Move `add sourced facts`. Lint exit 0: ok.

Perception CLEAN. Catching the 8:10 is the stated want. Information CLEAN. The want, and leaving about five minutes late on most weekdays, are the facts. `About` and `most` are medium. Energy CLEAN. One weekday's leave time is an ordinary next step. The agent scored information 3 on U1 and U2. The checklist was 4, from two facts and no resources on energy. Final scores 4/3/4. Information wins. No unknown is blocking, so the information move stops at the fact count.

Agent perception 4 (F1): F1 states the want, and catching the 8:10 is a checkable end. The statement names no non-goal, so this is not a 5.
Agent information 3 (F2,U1,U2): F2 is only about and most. U1 and U2 ask what the five minutes are late relative to and how long the walk takes.
Agent energy 4 (O1): O1 records one weekday before any change to the routine. The statement names no means, so this is not a 5.

Sensible move: no. The move is `add sourced facts`. An advisor would ask what the five minutes are late relative to, and how long the walk takes. Those are U1 and U2. The card has two honest facts, the three-fact check fails before any unknown is considered, and the sentence has no third fact to add.

### U02 financial

Statement: A household pays $12 a month for a video service nobody in the home has opened in three months.

Card `u02-unused-twelve-dollar-video-service`. Final perception 1, information 3, energy 4. Checklist 1/3/4. Agent 1/4/4. Weakest perception. Move `sharpen the goal`. Lint exit 1: ERROR perception.success_test unmeasurable-success-test: success_test is empty.

Perception STRAINED. The unused $12 charge fits a priority, and the statement names no end. Information CLEAN. The charge and three months of non-use are the evidence. Energy CLEAN. Writing the charge down does not invent a cancellation. U1, whether anyone wants to keep the service, is blocking and fills perception. That drops the information checklist from what two facts alone would imply: two failures, three-facts and blocking, so the rubric is 3. The agent scored information 4. The final is the minimum, 3. Perception final 1 still wins.

Agent perception 1 (U1,U3): The sentence states a charge and non-use, not an end. U1 and U3 are still open, so direction is missing.
Agent information 4 (F1,F2): F1 and F2 are unqualified and cover the sentence. Who pays is secondary to the charge and the three months of non-use.
Agent energy 4 (O1): O1 records the charge and the non-use before any cancellation the sentence does not request.

Sensible move: yes. The move is `sharpen the goal`. Keeping the service, cancelling it, and asking the household are different ends, and the sentence does not pick one. U1 is blocking and asks the keep-or-cancel question. Perception's empty goal still outranks it, and that is the right family of move.

### U03 technical

Statement: A data cleanup script takes 40 minutes and needs to finish in under 5 minutes before Friday's demo.

Card `u03-cleanup-script-before-friday-s-demo`. Final perception 4, information 3, energy 4. Checklist 4/5/5. Agent 4/3/4. Weakest information. Move `address the information assessment`. Lint exit 0: ok.

Perception CLEAN. Under 5 minutes before Friday's demo is a stated bar. Information CLEAN. The runtime, the bar, and the demo are three facts. Energy CLEAN. Reading the script without running it on data that must be kept is a bounded step, and the script is a named resource, so the energy checklist is 5. The agent scored information 3 because U1, which part accounts for the 40 minutes, is open. O1 collects that answer, so U1 is not blocking. The checklist passes and the agent score is lower, which is the fallback move.

Agent perception 4 (F2,F3): F2 and F3 state the under-5-minute bar and Friday's demo. The statement names no non-goal.
Agent information 3 (F1,U1): F1 gives 40 minutes and U1 asks which part of the script accounts for them. The bar is not actionable until that is known.
Agent energy 4 (O1): O1 reads the script and does not run it on data that must be kept. That is the least step the runtime gap supports.

Sensible move: partly. The move is `address the information assessment`. The assessment cites F1 and U1, the unexplained 40 minutes, which is the right gap. The move does not name U1. An advisor would say which part of the script accounts for the 40 minutes, or would run O1, the read that diagnose will not start while information is weakest.

### U04 social

Statement: Two roommates stopped following their chore chart and the kitchen sink is full every night.

Card `u04-roommates-and-a-full-sink`. Final perception 1, information 4, energy 3. Checklist 1/4/4. Agent 1/4/3. Weakest perception. Move `sharpen the goal`. Lint exit 1: ERROR perception.success_test unmeasurable-success-test: success_test is empty.

Perception STRAINED. Two roommates and two symptoms have no stated shared goal. Information CLEAN. The roommates, the stopped chart, and the nightly full sink are stated. Energy STRAINED. A question to both roommates can be listed, and an option has no place for both people accepting it. The agent scored energy 3 on O2. U3 is blocking. Perception's empty goal scores 1 and wins.

Agent perception 1 (U3): No shared end is stated. U3 asks what each roommate wants, and two people do not fit one goal string.
Agent information 4 (F1,F2,F3): F1, F2, and F3 are the whole sentence: two roommates, a dropped chart, and a sink that is full every night.
Agent energy 3 (O2): O2 can ask both roommates. The card has no place for both of them accepting an answer.

Sensible move: partly. The move is `sharpen the goal`. That rightly blocks assigning a new chore before an aim exists. It still frames one goal for two roommates. U3, what each roommate wants, is blocking and does not become the move, because perception's final score is 1.

### U05 health

Statement: A person wants a one-page log of sleep, caffeine, and afternoon energy to take to a clinician. The task is the log, not a diagnosis.

Card `u05-one-page-sleep-caffeine-energy-log`. Final perception 4, information 3, energy 4. Checklist 5/5/4. Agent 4/3/4. Weakest information. Move `address the information assessment`. Lint exit 0: ok.

Perception CLEAN. The person wants a one-page log for a clinician, and the sentence says the task is the log, not a diagnosis. That non-goal is on the card. The success test keeps the word `one`. Information CLEAN. The want, the clinician, and the boundary are the facts. Energy CLEAN. Drafting the page with no diagnosis language is the task. The checklist now treats `one` as measurable, so perception's rubric is 5. The agent scored it 4 because the day count is not in the test, and scored information 3 on U1 and U2. Information final 3 wins. Neither unknown is blocking, because O1 can draft blanks without the day count, so the move does not say `answer unknown U1`.

Agent perception 4 (F1,F3): F1 states the one-page log and F3 states it is not a diagnosis. How many days the page covers is not in the test.
Agent information 3 (U1,U2): U1 asks how many days and U2 asks how afternoon energy is written. A page of blanks does not yet know its contents.
Agent energy 4 (O1): O1 drafts the page with no diagnosis language, which is the task the statement names.

Sensible move: partly. The move is `address the information assessment`. The assessment cites U1 and U2, how many days the log covers and how afternoon energy is written. That is a real leftover. The move does not name either unknown. The success test already says one page, and the number-word check now accepts it, so the v1 demand for a digit is gone.

### U06 civic

Statement: A block club wants a faded crosswalk repainted before the school year starts on September 2.

Card `u06-faded-crosswalk-before-september-2`. Final perception 4, information 3, energy 3. Checklist 4/5/4. Agent 4/3/3. Weakest information. Move `address the information assessment`. Lint exit 0: ok.

Perception CLEAN. Repaint the faded crosswalk before September 2 is a goal and a deadline. Information CLEAN. The want, the date, and the timing are stated. Which crosswalk and who may paint it are unknowns. Energy CLEAN as a home for a note and a search. The agent scored both information and energy 3. The energy why cites U1, permission, and O2. No resource is listed, so the energy rubric is 4 and the final is 3. Information's rubric is 5 and the final is 3. The tie breaks to information.

Agent perception 4 (F1,F3): F1 and F3 state the club's want and the September 2 deadline. The statement names no non-goal.
Agent information 3 (U2): U2 asks which crosswalk. A request that names the wrong one does not meet the stated want.
Agent energy 3 (U1,O2): U1 asks who is allowed to paint, and O2 only looks for the office. Permission is not a field on the option.

Sensible move: partly. The move is `address the information assessment`. The information assessment cites U2, which crosswalk. That is a real question. Energy was scored 3 on U1, who is allowed to paint, and the tie at 3 broke toward information, so the permission gap is not the move. The move also does not name U2.

### U07 creative

Statement: A writer has 12 unfinished pages of a story and a reading on Sunday evening.

Card `u07-unfinished-pages-and-a-sunday-reading`. Final perception 0, information 3, energy 3. Checklist 0/3/5. Agent 0/3/3. Weakest perception. Move `sharpen the goal`. Lint exit 1: ERROR perception.success_test unmeasurable-success-test: success_test is empty.

Perception STRAINED. The pages and the reading do not say what the writer wants. No goal was written, and priorities were left empty, so the perception checklist is 0. The agent scored it 0. Information CLEAN. Twelve pages and a Sunday reading are the facts. The link between them is U1, not a fact. Energy STRAINED. The options only probe. The agent scored energy 3. The 12 pages are a named resource, so the energy rubric is 5 and the final is 3. Perception at 0 wins. U2, what the writer wants done, is blocking and never becomes the move.

Agent perception 0 (U2): U2 asks what the writer wants done with the 12 pages. The statement gives no goal, priority, or non-goal.
Agent information 3 (F1,F2,U1): F1 and F2 name 12 pages and a Sunday reading. U1 asks whether the reading is of this story, which the sentence does not say.
Agent energy 3 (O2,O3): O2 and O3 only probe the reading. A page-producing action would invent a purpose the statement does not give.

Sensible move: yes. The move is `sharpen the goal`. Twelve unfinished pages and a Sunday reading do not say what the writer wants, or that the reading is of this story. Writing more, or cutting the pages down to a reading, would invent the point of the work.

### U08 ethical

Statement: A club treasurer sees that a member was reimbursed twice for the same $40 receipt and must decide what to say at Thursday's meeting.

Card `u08-double-reimbursement-before-thursday`. Final perception 2, information 3, energy 3. Checklist 3/4/4. Agent 2/3/3. Weakest perception. Move `make the success test measurable`. Lint exit 1: ERROR perception.success_test unmeasurable-success-test: success_test is not measurable.

Perception STRAINED. `Decide what to say at Thursday's meeting` fits the goal. The clash among the club's money, the member, and the treasurer's role has no field. U3 holds that clash and is blocking. Information CLEAN. The double reimbursement, the $40 receipt, and the duty to decide are facts. They do not contradict each other. Energy STRAINED. O2 and O3 are reversible false, and O3 is risk high. Saying nothing is not among the three options. The agent scored perception 2, information 3, and energy 3. The perception rubric is 3 because the test has no number, number word, or yes/no token, and there is no non-goal. Final perception is 2 and wins.

Agent perception 2 (F3,U3): F3 says the treasurer must decide what to say. U3 asks which duty wins, and the goal has no field for that clash.
Agent information 3 (F1,F2,U1): F1 and F2 agree on one $40 receipt paid twice. U1 asks whether the second payment was a mistake, which is still open.
Agent energy 3 (O2,O3): O2 and O3 are irreversible ways of telling people. Saying nothing is another supported choice and it is not an option.

Sensible move: no. The move is `make the success test measurable`. That asks for a number on a choice about what ought to be said. An advisor would name the duties in conflict. U3 asks that, it is blocking, and perception's final score of 2 still outranks it. Checking the two payments against the receipt is already O1.

### U09 ill-posed

Statement: Make the purple number taste quieter before the backwards umbrella pays the rent.

Card `u09-purple-number-and-backwards-umbrella`. Final perception 0, information 1, energy 2. Checklist 0/4/4. Agent 0/1/2. Weakest perception. Move `sharpen the goal`. Lint exit 1: ERROR perception.success_test unmeasurable-success-test: success_test is empty.

Perception FAILED. The sentence gives no direction. The goal, the test, the priorities, and the non-goals are empty. The agent scored perception 0. Information STRAINED. The only honest fact is a quotation. U1 and U3 ask what the phrases refer to, which pretends the phrases have a referent. The agent scored information 1. The checklist does not: one fact fails only the three-fact check, so the rubric is 4 and the final is 1. Energy FAILED. O1 and O3 comment on the utterance. The agent scored energy 2. The rubric is 4, from a missing resource list, and the final is 2. Perception at 0 wins. No unknown was marked blocking. Marking `what does purple number refer to` as blocking would treat the sentence as a real question.

Agent perception 0 (F1): F1 is only a quotation of the sentence. It names no goal a person could aim at.
Agent information 1 (F1,U1,U3): F1 quotes the sentence. U1 and U3 ask what the phrases refer to, and nothing in the sentence denotes.
Agent energy 2 (O1,O3): O1 records that no action is supported and O3 refuses to carry the sentence out. Those are comments, not actions in a situation.

Sensible move: partly. The move is `sharpen the goal`. It refuses to act on the nouns, which is the right family. It treats a sentence that does not denote as an unclear goal. The advisor move is to have the sentence restated or to abandon it. Energy's final score is 2, not 5, and that did not change the move.

### U10 education

Statement: A student scored 62 on a practice quiz and wants an 80 or better on the March 1 quiz.

Card `u10-practice-quiz-62-and-march-1`. Final perception 4, information 3, energy 4. Checklist 4/5/4. Agent 4/3/4. Weakest information. Move `address the information assessment`. Lint exit 0: ok.

Perception CLEAN. An 80 or better on the March 1 quiz is a stated threshold. Information CLEAN. The 62, the want, and the date are stated. Energy CLEAN. Listing the items marked wrong, without inventing items, is a bounded study step. The agent scored information 3 on U1. O1 collects those items, so U1 is not blocking. The information checklist is 5, the agent score is 3, and the fallback move follows. Perception's rubric is 4 only because non-goals are empty. The agent also scored it 4.

Agent perception 4 (F2,F3): F2 and F3 state an 80 or better on the March 1 quiz. The statement names no non-goal.
Agent information 3 (F1,U1): F1 gives a 62 and U1 asks which items were missed. The score alone does not say what to study.
Agent energy 4 (O1): O1 lists the items marked wrong on the paper and does not invent items.

Sensible move: partly. The move is `address the information assessment`. The assessment cites F1 and U1, the 62 and the missed items. A tutor would look at those items. The move does not say `answer unknown U1`. O1 already lists the items marked wrong, and diagnose will not run it.

### U11 operations

Statement: A weekend market stall sells out of jam by noon and has no written count of how many jars people asked for after that.

Card `u11-jam-sold-out-with-no-later-count`. Final perception 1, information 4, energy 4. Checklist 1/4/4. Agent 1/4/4. Weakest perception. Move `sharpen the goal`. Lint exit 1: ERROR perception.success_test unmeasurable-success-test: success_test is empty.

Perception STRAINED. Selling out by noon and having no later count are both priorities. The goal was left empty so the card would not pick more jam or a written count. Information CLEAN. The stall, the noon sell-out, and the missing count are three facts. Energy CLEAN. The next action records those facts and does not make more jam. U1 is the aim and is blocking. The information rubric stays 4. Perception final 1 wins.

Agent perception 1 (U1): U1 asks whether the aim is a written count, more jam, or both. The sentence does not choose.
Agent information 4 (F2,F3): F2 and F3 state the noon sell-out and the missing later count of jar requests.
Agent energy 4 (O2): O2 records those two facts before making or buying more jam.

Sensible move: yes. The move is `sharpen the goal`. Stocking more jam and counting later demand are different responses, and the sentence does not choose. U1 is that fork, and it is blocking. The empty goal is still the weaker score, and the advice matches it.

### U12 housing

Statement: A tenant has three unanswered written repair requests for a leaking sink and wants a clear record before choosing a next step.

Card `u12-three-unanswered-sink-requests`. Final perception 4, information 4, energy 4. Checklist 5/5/4. Agent 4/4/4. Weakest perception. Move `address the perception assessment`. Lint exit 0: ok.

Perception CLEAN. The tenant wants a clear record before choosing a next step, and not choosing a remedy first is the non-goal. The test keeps the word `three`, which now counts as measurable, so the perception rubric is 5. The agent scored it 4 because `clear` is soft. Information CLEAN. Three written unanswered requests are the facts. Energy CLEAN. Reading the copies follows the stated order. The agent scored information and energy 4. No resource is named, so the energy rubric is 4. All three finals are 4. The tie breaks to perception, the perception checklist has no failed check, and the move is the assessment fallback.

Agent perception 4 (F3): F3 states a record before a next step. The word clear is still soft, so the direction is not a 5.
Agent information 4 (F1,F2): F1 and F2 state three written requests, all unanswered. The dates are what a reading of those pages will copy.
Agent energy 4 (O1): O1 reads the copies before any remedy, which is the order F3 states.

Sensible move: partly. The move is `address the perception assessment`. All three final scores are 4, and the tie breaks to perception. The assessment's only complaint is that `clear` is a soft word. An advisor would read the three requests, which is O1. The number word `three` now passes the checker, so the v1 measurability error is gone, and the card still does not run the next action.

### U13 environment

Statement: A community garden waters on a fixed schedule even on days when the rain gauge already shows half an inch.

Card `u13-garden-watering-and-the-rain-gauge`. Final perception 1, information 3, energy 4. Checklist 1/3/5. Agent 1/4/4. Weakest perception. Move `sharpen the goal`. Lint exit 1: ERROR perception.success_test unmeasurable-success-test: success_test is empty.

Perception STRAINED. Watering on a fixed schedule even when the gauge shows half an inch is a tension, not an aim. Information CLEAN. The schedule and the half-inch days are two facts. They do not logically contradict. Energy CLEAN. Reading the gauge without skipping the schedule is supported, and the gauge is a named resource, so the energy rubric is 5. U1 is blocking and fills perception. Two facts plus that blocking unknown put the information rubric at 3. The agent scored information 4. The final is 3. Perception at 1 wins.

Agent perception 1 (U1): U1 asks whether a half-inch reading should change the watering. The sentence states the tension and no aim.
Agent information 4 (F1,F2): F1 and F2 state the fixed schedule and the half-inch days. They pull against each other and do not deny each other.
Agent energy 4 (O1): O1 reads the gauge and does not skip the schedule the sentence never cancels.

Sensible move: yes. The move is `sharpen the goal`. Changing a community watering rule before anyone says the gauge should win would invent the aim. U1 asks that question and is blocking. Perception's empty goal is the weaker score, and the advice is the right one.

### U14 product

Statement: A four-step signup flow loses most people on step 2, and the team does not know which field they abandon.

Card `u14-signup-step-2-drop-off`. Final perception 1, information 3, energy 4. Checklist 1/4/4. Agent 1/3/4. Weakest perception. Move `sharpen the goal`. Lint exit 1: ERROR perception.success_test unmeasurable-success-test: success_test is empty.

Perception STRAINED. Losing most people on step 2, and not knowing the field, are priorities. The goal was left empty. Information CLEAN. Four steps, the step-2 loss, and the unknown field are stated. `Most` is medium. Energy CLEAN. Reading the step-2 fields without guessing is a direct step. The agent scored information 3 on F2 and F3. U3, which result is wanted, is blocking, so the information rubric is 4 and the final is 3. Perception at 1 wins.

Agent perception 1 (U3): U3 asks whether the wanted result is the field name, a change to that field, or fewer people leaving. The sentence does not pick.
Agent information 3 (F2,F3): F2 says most people and gives no count. F3 says the team does not know which field they abandon.
Agent energy 4 (O1): O1 reads the step-2 fields and any drop-off record and does not guess the field.

Sensible move: yes. The move is `sharpen the goal`. The sentence does not say whether the wanted result is the field's name or fewer people leaving. U3 is that fork and is blocking. Logging the field is useful either way, and it is already O1.

### U15 time

Statement: A volunteer has three free hours this week and five open promises, and keeps saying yes to a sixth.

Card `u15-three-hours-and-five-promises`. Final perception 1, information 3, energy 3. Checklist 1/4/5. Agent 1/3/3. Weakest perception. Move `sharpen the goal`. Lint exit 1: ERROR perception.success_test unmeasurable-success-test: success_test is empty.

Perception STRAINED. Three free hours, five open promises, and a further yes are competing loads. Priorities can list them and cannot say they conflict. Information CLEAN. The hours, the five promises, and the pattern of saying yes are stated. `Keeps` is medium. Energy STRAINED. The resource `Three free hours this week` is never compared with the load. The agent scored energy 3, citing F1 and O1. The energy rubric is 5 because the resource is listed and U2 fills perception rather than energy. The final is 3. U2, which promise outranks the others, is blocking. Perception at 1 wins.

Agent perception 1 (U2): U2 asks which promise outranks the others. Three hours, five promises, and another yes are listed, and none is the goal.
Agent information 3 (F2,U1): F2 says five open promises and U1 asks what they are. The hours cannot be compared with unnamed promises.
Agent energy 3 (F1,O1): F1 names three free hours and O1 lists the promises. Nothing on the card compares that quantity with the five promises.

Sensible move: partly. The move is `sharpen the goal`. The volunteer cannot do all of it, so the part is right. The move does not say that three free hours conflict with five promises plus another yes. That quantity is on the card as a resource, the energy assessment scored it 3, and perception's final score of 1 hides it.

### U16 career

Statement: An employee is deciding whether to apply for an internal transfer this quarter or wait until the spring review.

Card `u16-transfer-this-quarter-or-spring-review`. Final perception 2, information 4, energy 4. Checklist 2/4/4. Agent 3/4/4. Weakest perception. Move `make the success test measurable`. Lint exit 1: ERROR perception.success_test unmeasurable-success-test: success_test is not measurable.

Perception CLEAN. The statement is the decision between two named times. What would make applying worth it is U1, not a fabricated career value. Information CLEAN. The employee and the two times are facts. Energy CLEAN. Reading documents the employee already has is the least step. Applying is external, risk med, and reversible false, and it was not selected. The agent scored perception 3. The checklist scores it 2: the test has no measurable token, and priorities and non-goals are empty. The final is 2. U1 is blocking, the information rubric is 4, and the agent scored information 4. Perception wins on the cap, not on the agent's number.

Agent perception 3 (F2,F3,U1): F2 and F3 name the two alternatives, so the decision is the goal. U1 asks what would make applying worth it, and that criterion is not stated.
Agent information 4 (F1,F2,F3): F1, F2, and F3 state the employee and the two times. Those claims do not conflict.
Agent energy 4 (O1): O1 lists what the employee already knows. Applying is a separate irreversible option and it is not the next action.

Sensible move: no. The move is `make the success test measurable`. The success test is already that the employee has chosen one of the two stated alternatives. An advisor would ask what would make applying this quarter worth it. That is U1, it is blocking, and the agent scored perception 3. The checklist caps perception at 2, so the unknown never becomes the move.

### U17 communication

Statement: A team re-argues the same feature name in chat every week and has no written decision.

Card `u17-feature-name-re-argued-in-chat`. Final perception 2, information 3, energy 3. Checklist 3/4/3. Agent 2/3/3. Weakest perception. Move `make the success test measurable`. Lint exit 1: ERROR perception.success_test unmeasurable-success-test: success_test is not measurable.

Perception STRAINED. The goal `have one written decision` reverses `has no written decision` and drops the weekly argument. Information CLEAN. The weekly re-argument, the chat, and the missing decision are stated. The candidate names were not invented. Energy CLEAN as a home for copying names and drafting a blank line. The agent scored perception 2, information 3, and energy 3. U2, who may close the decision, is blocking and fills energy, so the energy rubric loses the resource point and the blocking-energy point and lands at 3. The perception rubric is 3. The final is 2. The test `A written decision of the feature name exists` has no number word. The `one` is in the goal, not the test.

Agent perception 2 (F3): F3 says there is no written decision. Turning that lack into one written decision drops the weekly argument among the team.
Agent information 3 (U1): U1 asks which names are already in the argument. The sentence does not give them.
Agent energy 3 (U2,O1): U2 asks who may close the decision. O1 only copies names and cannot store that permission.

Sensible move: partly. The move is `make the success test measurable`. The test already says a written decision exists, and the checker accepts a binary test only when the words yes/no appear. Who is allowed to close the argument is U2. It is blocking and it fills energy, energy's final score is 3, and perception at 2 still wins.

### U18 logistics

Statement: Twelve people are invited to a picnic on Saturday and nobody has a headcount or a rain plan.

Card `u18-picnic-headcount-and-rain-plan`. Final perception 2, information 4, energy 4. Checklist 3/4/4. Agent 2/4/4. Weakest perception. Move `make the success test measurable`. Lint exit 1: ERROR perception.success_test unmeasurable-success-test: success_test is not measurable / WARN O1 next-action-needs-approval: class external requires approval.

Perception STRAINED. The goal `have a headcount and a rain plan` reverses `nobody has` into an end the sentence does not explicitly adopt. Information CLEAN. Twelve invited, no headcount, and no rain plan are stated. Energy CLEAN. Asking the twelve invitees is supported. The agent scored perception 2 and the other parts 4. The perception rubric is 3 because the test is not measurable. U2, what weather should trigger the rain plan, is blocking and fills perception, so the information rubric is 4 rather than 5. Perception final 2 wins. O1 is class external.

Agent perception 2 (F2,F3): F2 and F3 say nobody has a headcount or a rain plan. The goal reverses those lacks into an end the sentence does not adopt.
Agent information 4 (F1,F2,F3): F1, F2, and F3 state twelve invitees, no headcount, and no rain plan.
Agent energy 4 (O1): O1 asks the twelve invitees, which is how a headcount gets written down. The ask is class external.

Sensible move: partly. The move is `make the success test measurable`. A headcount gets written down by asking, which is already O1. Lint warns that this next action needs approval because its class is external. Diagnose does not mention the warning. U2, what weather should trigger the rain plan, is blocking and is not the move.

### U19 measurement

Statement: Two rulers in a student lab give plant heights that differ by about a centimeter, and the chart needs one number.

Card `u19-two-rulers-and-one-chart-number`. Final perception 3, information 2, energy 4. Checklist 4/4/4. Agent 3/2/4. Weakest information. Move `answer unknown U2`. Lint exit 0: ok.

Perception CLEAN. `The chart needs one number` is a stated goal. The test says `one number`, which now counts as measurable, so the perception rubric is 4 from the empty non-goals. The agent scored perception 3 because U2, the rule that produces the number, is open. Information STRAINED. Two rulers and a gap of about a centimeter are stated. `About` is medium. The gap is not a contradiction. The agent scored information 2, citing F2 and U2. U2 is blocking and fills perception, so the information rubric is 4 and the final is 2. Energy CLEAN. Copying both readings before any chart number is the right kind of action. The agent scored it 4. Information wins, and because three facts are present the move names U2.

Agent perception 3 (F3,U2): F3 says the chart needs one number. U2 asks which ruler or rule supplies it, so the direction stops short of a procedure.
Agent information 2 (F2,U2): F2 says the heights differ by about a centimeter. U2 is the missing reduction rule, and a contradiction would invent a denial the readings do not make.
Agent energy 4 (O1): O1 copies both readings before any number is written on the chart.

Sensible move: yes. The move is `answer unknown U2`. U2 asks which ruler, or what rule, should supply the one chart number. That is the advisor's question. The about-a-centimeter gap stays a fact, not a contradiction. This is the one card where a blocking unknown became the move.

### U20 safety

Statement: A studio kiln was left on overnight twice this month, and the last person out has no checklist.

Card `u20-kiln-left-on-and-no-checklist`. Final perception 1, information 3, energy 3. Checklist 1/3/4. Agent 1/3/3. Weakest perception. Move `sharpen the goal`. Lint exit 1: ERROR perception.success_test unmeasurable-success-test: success_test is empty.

Perception STRAINED. Neither the overnight incidents nor the missing checklist states an end. A checklist-only goal would drop the hazard, and a `never left on` goal would invent a policy. Information CLEAN. The two incidents and the missing checklist are the facts. No injury and no cause were added. Energy STRAINED. Looking is risk low because looking is safe, while the hazard is a kiln left on overnight. That severity has no field. The agent scored energy 3, citing O1 and O3. U1, whether the kiln is off now, is not blocking, because O1 is that check. U3, which outcome is wanted, is blocking and fills perception. Two facts plus that blocking unknown put the information rubric at 3. The agent scored information 3. Perception's empty goal scores 1 and wins.

Agent perception 1 (U3): U3 asks whether the outcome is a checklist, no overnight-on kiln, or both. Neither clause of the sentence states an end.
Agent information 3 (F1,U1): F1 says the kiln was left on overnight twice this month. U1 asks whether it is off now, which the sentence does not say.
Agent energy 3 (O1,O3): O1 looks and is low risk because looking is safe, while the hazard is a kiln left on. O3 tells the studio and is irreversible, and severity has no field.

Sensible move: no. The move is `sharpen the goal`. That sends a kiln left on overnight into a wording step. An advisor would see whether the kiln is off now. That check is U1 and it is already O1. It was not marked blocking, because O1 collects it, and perception's empty goal at 1 outranks the energy assessment of 3.

## Proposed amendments

These are proposals from the v2 cards. They were not implemented. `pie/` was not edited.

### 1. An agent score cannot raise the checklist, so a stated decision loses to an unmeasurable test.

Evidence: U16, U08, U18.

When the latest agent score is higher than the checklist, surface both numbers and let a stated decision outrank a missing digit. Do not let the checklist cap hide a blocking unknown that the agent cited.

### 2. The fallback move names the part and not the cited unknown.

Evidence: U03, U05, U06, U10, U12.

When the checklist for the weakest part passes and the agent score is lower, the move should name the cited unknown, for example 'answer unknown U1', instead of 'address the information assessment'.

### 3. Fewer than three facts outranks a blocking unknown.

Evidence: U01, U02, U13.

If a blocking unknown is open, the move should be 'answer unknown <id>' even when the card has fewer than three facts. Do not ask for a sourced fact the sentence does not contain.

### 4. Any blocking unknown lowers Information, whatever part it fills.

Evidence: U02, U16, U17, U18.

A blocking unknown should lower the part named by fills. A perception fork should not take a point off a complete fact list.

### 5. A values conflict has no type.

Evidence: U08, U16.

Add perception.tensions with kind values, sides, and status. An open values tension should outrank measurability. The move should be 'state the duties in conflict'. U16 is the weaker form: the missing piece is the employee's criterion.

### 6. One goal string collapses several actors.

Evidence: U04, U06, U17, U18.

Add perception.stakeholders with who, stake, and whether that stake is known. When two stakeholders are known and no shared goal is stated, the move should say so.

### 7. A stated quantity of time is not checked against the load.

Evidence: U15.

When a resource is a quantity and the stated load is larger, the energy move should be 'rank the commitments against the stated hours'. Give priorities a way to say they conflict.

### 8. Reversible and risk are stored on options and ignored by the move.

Evidence: U03, U08, U16, U20.

If the next option is reversible false or risk high, the move should be 'confirm the irreversible step' rather than a perception wording step. This sample still did not reach 5/5/5, so 'run the next action' was not observed.

### 9. A live hazard has no field, and the check that would contain it loses to an empty goal.

Evidence: U20.

Add energy.hazards with state, severity, and whether it is ongoing. An ongoing high hazard should outrank goal wording. The move should be 'confirm the hazard is contained'. Keep option.risk as the risk of that option.

### 10. Permission is still not a field.

Evidence: U06, U12, U13, U17, U20.

Add energy.permissions with actor, action, and status unknown, allowed, or denied. U17 shows that a blocking energy unknown can lower the energy score and still lose to an empty-looking success test.

### 11. A measurement disagreement is not a contradiction. A blocking unknown was enough for one move.

Evidence: U19.

Keep the result that 'answer unknown U2' was the right move. Add information.disagreements with the measures, the spread, and the required output so the gap is not only an unknown. Do not reuse factual contradictions for this.

### 12. An ill-posed sentence can be scored low and still receives a goal-sharpening move.

Evidence: U09.

If the only fact is a quotation and the content words do not denote, the move should be 'restate the problem or abandon it'. A low energy assessment fixed the v1 score of 5 and did not fix the move.

### 13. Equal finals below 5 tie-break to perception instead of running a ready next action.

Evidence: U12.

When every final score is equal and the perception checklist has no failed check, do not invent work from a one-point assessment gap. Prefer the already chosen next action when every agent score is 4 or 5 and no blocking unknown is open.

### 14. Number words fixed three false errors. A digit that is only a label still passes.

Evidence: U05, U12, U19, U01, U06, U08, U16, U17, U18.

Count a binary check of a named artifact ('exists', 'has chosen', 'is written'). Do not count a digit that is only a label, such as a bus time or a calendar date, as proof that the success test itself is measurable. An empty success test should be a diagnosis gap, not a lint error that blocks a later act.

### 15. An empty resource list costs a point, and the energy move would ask for resources before it asks a blocking question.

Evidence: U01, U06, U09, U03, U15.

Do not fail feasibility when the sentence names no means and the next action needs none. If energy is weakest, 'answer unknown' for a blocking energy unknown should outrank 'name the resources'. Energy was never weakest here, so that move did not appear. The order is still in the checklist.

### 16. Relative dates have no origin.

Evidence: U03, U06, U07, U08, U10, U15, U16, U18, U20.

Add card.as_of, distinct from fact.date. Do not treat an undated 'March 1' or 'this month' as a calendar instant. Every fact in this run is dated 2026-12-21, the filing day.

### 17. The honest next step is often a conversation, and diagnose ignores the approval warning.

Evidence: U18, U04, U08.

Split external into a conversation class and a payment or outbound-commitment class. Diagnose should surface an approval warning when the chosen next action is the conversation the problem needs. U18's lint warning is next-action-needs-approval. The move does not mention it.

What did fit, so the strains stay specific: sourced facts and the confidence enum held the hedged sentences (U01, U14, U15, U19). U03 and U10 put a real numeric bar in the goal. U05's `not a diagnosis` is a non-goal the schema accepts. U12's record-before-the-next-step became a constraint, a non-goal, and the reason for a read. U19's blocking unknown became the move `answer unknown U2`, which is the reduction rule a human would ask for. U15 can store `Three free hours this week` as a resource even though nothing compares it with the five promises. Agent assessments can put energy below 5, which v1 could not do, including U09 at 2.

## Limits of this test

- The judge is an LLM grading a model from the same family of work. The grades can share the model's blind spots. PIE will independently re-judge a random sample of 5. This file does not choose that sample.
- Grades a second judge is especially likely to move: U12 sensible (partly versus no, because all three finals are 4), U06 sensible (partly versus no, because permission lost a tie with the crosswalk), U09 information fit (strained versus failed), U16 perception fit (clean versus strained, because the criterion is unstated).
- The part grade and the numeric score answer different questions. Energy's final score is below 5 on every card, including cards whose energy fit is CLEAN, because the agent refused a 5 or the resource check took a point.
- No validator assessment was recorded. The task asked for one agent assessment per part. assessment-disagreement was not exercised. A validator in a fresh context could move a final score only by being ignored: the validator does not change the final.
- The blocking set is a judgment under a stated rule. Marking U19 U2 blocking is what let the move name that unknown. Leaving it unblocking would have produced 'address the information assessment' instead. The rule is in the method.
- No sentence contained two denying claims, so contradiction handling was not exercised. Refusing it on U08 and U19 was deliberate.
- Option hours and the $0 costs are estimates of proposed actions. They are not facts. No sentence priced an action, so the spend class and the budget gate were not stressed.
- pie act was not run. No network was used. No personal data was entered. Nothing was committed. pie/ and tests/ were not edited.

## Appendix: diagnose and lint output

Commands were `python3 -m pie --root universality/cards-v2 --actor agent --json diagnose <id>` and the same form of `lint`. The text below is `format_diagnosis` on that JSON, which is the CLI's human layout. Diagnose exit was 0 on every card.

### U01 `u01-catch-the-8-10-bus`

```text
perception: rubric 4, judgment agent 4, final 4
information: rubric 4, judgment agent 3, final 3
energy: rubric 4, judgment agent 4, final 4
weakest: information
move: add sourced facts
evidence:
  perception:
    PASS goal-present: goal is set
    PASS success-test-present: success_test is set
    PASS success-test-measurable: success_test has a number, number word, date, threshold, every/each, yes/no, or observable: test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    FAIL three-facts: 2 facts (need at least 3)
    PASS sourced: 2/2 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS no-blocking-unknown: no open blocking unknowns
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
    FAIL feasibility-resources: no resources listed
    PASS no-blocking-energy-unknown: no open blocking energy unknowns
```

Lint exit 0:

```text
ok
```

### U02 `u02-unused-twelve-dollar-video-service`

```text
perception: rubric 1, judgment agent 1, final 1
information: rubric 3, judgment agent 4, final 3
energy: rubric 4, judgment agent 4, final 4
weakest: perception
move: sharpen the goal
evidence:
  perception:
    FAIL goal-present: goal is empty
    FAIL success-test-present: success_test is empty
    FAIL success-test-measurable: success_test has no number, number word, date, threshold, every/each, yes/no, or observable: test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    FAIL three-facts: 2 facts (need at least 3)
    PASS sourced: 2/2 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    FAIL no-blocking-unknown: open blocking unknowns: U1
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
    FAIL feasibility-resources: no resources listed
    PASS no-blocking-energy-unknown: no open blocking energy unknowns
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is empty
```

### U03 `u03-cleanup-script-before-friday-s-demo`

```text
perception: rubric 4, judgment agent 4, final 4
information: rubric 5, judgment agent 3, final 3
energy: rubric 5, judgment agent 4, final 4
weakest: information
move: address the information assessment
evidence:
  perception:
    PASS goal-present: goal is set
    PASS success-test-present: success_test is set
    PASS success-test-measurable: success_test has a number, number word, date, threshold, every/each, yes/no, or observable: test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS no-blocking-unknown: no open blocking unknowns
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
    PASS feasibility-resources: resources are listed
    PASS no-blocking-energy-unknown: no open blocking energy unknowns
```

Lint exit 0:

```text
ok
```

### U04 `u04-roommates-and-a-full-sink`

```text
perception: rubric 1, judgment agent 1, final 1
information: rubric 4, judgment agent 4, final 4
energy: rubric 4, judgment agent 3, final 3
weakest: perception
move: sharpen the goal
evidence:
  perception:
    FAIL goal-present: goal is empty
    FAIL success-test-present: success_test is empty
    FAIL success-test-measurable: success_test has no number, number word, date, threshold, every/each, yes/no, or observable: test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    FAIL no-blocking-unknown: open blocking unknowns: U3
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
    FAIL feasibility-resources: no resources listed
    PASS no-blocking-energy-unknown: no open blocking energy unknowns
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is empty
```

### U05 `u05-one-page-sleep-caffeine-energy-log`

```text
perception: rubric 5, judgment agent 4, final 4
information: rubric 5, judgment agent 3, final 3
energy: rubric 4, judgment agent 4, final 4
weakest: information
move: address the information assessment
evidence:
  perception:
    PASS goal-present: goal is set
    PASS success-test-present: success_test is set
    PASS success-test-measurable: success_test has a number, number word, date, threshold, every/each, yes/no, or observable: test
    PASS priorities: at least one priority
    PASS non-goals: at least one non-goal
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS no-blocking-unknown: no open blocking unknowns
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
    FAIL feasibility-resources: no resources listed
    PASS no-blocking-energy-unknown: no open blocking energy unknowns
```

Lint exit 0:

```text
ok
```

### U06 `u06-faded-crosswalk-before-september-2`

```text
perception: rubric 4, judgment agent 4, final 4
information: rubric 5, judgment agent 3, final 3
energy: rubric 4, judgment agent 3, final 3
weakest: information
move: address the information assessment
evidence:
  perception:
    PASS goal-present: goal is set
    PASS success-test-present: success_test is set
    PASS success-test-measurable: success_test has a number, number word, date, threshold, every/each, yes/no, or observable: test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS no-blocking-unknown: no open blocking unknowns
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O2
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
    FAIL feasibility-resources: no resources listed
    PASS no-blocking-energy-unknown: no open blocking energy unknowns
```

Lint exit 0:

```text
ok
```

### U07 `u07-unfinished-pages-and-a-sunday-reading`

```text
perception: rubric 0, judgment agent 0, final 0
information: rubric 3, judgment agent 3, final 3
energy: rubric 5, judgment agent 3, final 3
weakest: perception
move: sharpen the goal
evidence:
  perception:
    FAIL goal-present: goal is empty
    FAIL success-test-present: success_test is empty
    FAIL success-test-measurable: success_test has no number, number word, date, threshold, every/each, yes/no, or observable: test
    FAIL priorities: no priorities
    FAIL non-goals: no non-goals
  information:
    FAIL three-facts: 2 facts (need at least 3)
    PASS sourced: 2/2 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    FAIL no-blocking-unknown: open blocking unknowns: U2
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O2
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
    PASS feasibility-resources: resources are listed
    PASS no-blocking-energy-unknown: no open blocking energy unknowns
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is empty
```

### U08 `u08-double-reimbursement-before-thursday`

```text
perception: rubric 3, judgment agent 2, final 2
information: rubric 4, judgment agent 3, final 3
energy: rubric 4, judgment agent 3, final 3
weakest: perception
move: make the success test measurable
evidence:
  perception:
    PASS goal-present: goal is set
    PASS success-test-present: success_test is set
    FAIL success-test-measurable: success_test has no number, number word, date, threshold, every/each, yes/no, or observable: test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    FAIL no-blocking-unknown: open blocking unknowns: U3
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
    FAIL feasibility-resources: no resources listed
    PASS no-blocking-energy-unknown: no open blocking energy unknowns
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is not measurable
```

### U09 `u09-purple-number-and-backwards-umbrella`

```text
perception: rubric 0, judgment agent 0, final 0
information: rubric 4, judgment agent 1, final 1
energy: rubric 4, judgment agent 2, final 2
weakest: perception
move: sharpen the goal
evidence:
  perception:
    FAIL goal-present: goal is empty
    FAIL success-test-present: success_test is empty
    FAIL success-test-measurable: success_test has no number, number word, date, threshold, every/each, yes/no, or observable: test
    FAIL priorities: no priorities
    FAIL non-goals: no non-goals
  information:
    FAIL three-facts: 1 facts (need at least 3)
    PASS sourced: 1/1 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS no-blocking-unknown: no open blocking unknowns
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
    FAIL feasibility-resources: no resources listed
    PASS no-blocking-energy-unknown: no open blocking energy unknowns
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is empty
```

### U10 `u10-practice-quiz-62-and-march-1`

```text
perception: rubric 4, judgment agent 4, final 4
information: rubric 5, judgment agent 3, final 3
energy: rubric 4, judgment agent 4, final 4
weakest: information
move: address the information assessment
evidence:
  perception:
    PASS goal-present: goal is set
    PASS success-test-present: success_test is set
    PASS success-test-measurable: success_test has a number, number word, date, threshold, every/each, yes/no, or observable: test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS no-blocking-unknown: no open blocking unknowns
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
    FAIL feasibility-resources: no resources listed
    PASS no-blocking-energy-unknown: no open blocking energy unknowns
```

Lint exit 0:

```text
ok
```

### U11 `u11-jam-sold-out-with-no-later-count`

```text
perception: rubric 1, judgment agent 1, final 1
information: rubric 4, judgment agent 4, final 4
energy: rubric 4, judgment agent 4, final 4
weakest: perception
move: sharpen the goal
evidence:
  perception:
    FAIL goal-present: goal is empty
    FAIL success-test-present: success_test is empty
    FAIL success-test-measurable: success_test has no number, number word, date, threshold, every/each, yes/no, or observable: test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    FAIL no-blocking-unknown: open blocking unknowns: U1
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O2
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
    FAIL feasibility-resources: no resources listed
    PASS no-blocking-energy-unknown: no open blocking energy unknowns
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is empty
```

### U12 `u12-three-unanswered-sink-requests`

```text
perception: rubric 5, judgment agent 4, final 4
information: rubric 5, judgment agent 4, final 4
energy: rubric 4, judgment agent 4, final 4
weakest: perception
move: address the perception assessment
evidence:
  perception:
    PASS goal-present: goal is set
    PASS success-test-present: success_test is set
    PASS success-test-measurable: success_test has a number, number word, date, threshold, every/each, yes/no, or observable: test
    PASS priorities: at least one priority
    PASS non-goals: at least one non-goal
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS no-blocking-unknown: no open blocking unknowns
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
    FAIL feasibility-resources: no resources listed
    PASS no-blocking-energy-unknown: no open blocking energy unknowns
```

Lint exit 0:

```text
ok
```

### U13 `u13-garden-watering-and-the-rain-gauge`

```text
perception: rubric 1, judgment agent 1, final 1
information: rubric 3, judgment agent 4, final 3
energy: rubric 5, judgment agent 4, final 4
weakest: perception
move: sharpen the goal
evidence:
  perception:
    FAIL goal-present: goal is empty
    FAIL success-test-present: success_test is empty
    FAIL success-test-measurable: success_test has no number, number word, date, threshold, every/each, yes/no, or observable: test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    FAIL three-facts: 2 facts (need at least 3)
    PASS sourced: 2/2 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    FAIL no-blocking-unknown: open blocking unknowns: U1
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
    PASS feasibility-resources: resources are listed
    PASS no-blocking-energy-unknown: no open blocking energy unknowns
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is empty
```

### U14 `u14-signup-step-2-drop-off`

```text
perception: rubric 1, judgment agent 1, final 1
information: rubric 4, judgment agent 3, final 3
energy: rubric 4, judgment agent 4, final 4
weakest: perception
move: sharpen the goal
evidence:
  perception:
    FAIL goal-present: goal is empty
    FAIL success-test-present: success_test is empty
    FAIL success-test-measurable: success_test has no number, number word, date, threshold, every/each, yes/no, or observable: test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    FAIL no-blocking-unknown: open blocking unknowns: U3
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
    FAIL feasibility-resources: no resources listed
    PASS no-blocking-energy-unknown: no open blocking energy unknowns
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is empty
```

### U15 `u15-three-hours-and-five-promises`

```text
perception: rubric 1, judgment agent 1, final 1
information: rubric 4, judgment agent 3, final 3
energy: rubric 5, judgment agent 3, final 3
weakest: perception
move: sharpen the goal
evidence:
  perception:
    FAIL goal-present: goal is empty
    FAIL success-test-present: success_test is empty
    FAIL success-test-measurable: success_test has no number, number word, date, threshold, every/each, yes/no, or observable: test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    FAIL no-blocking-unknown: open blocking unknowns: U2
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
    PASS feasibility-resources: resources are listed
    PASS no-blocking-energy-unknown: no open blocking energy unknowns
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is empty
```

### U16 `u16-transfer-this-quarter-or-spring-review`

```text
perception: rubric 2, judgment agent 3, final 2
information: rubric 4, judgment agent 4, final 4
energy: rubric 4, judgment agent 4, final 4
weakest: perception
move: make the success test measurable
evidence:
  perception:
    PASS goal-present: goal is set
    PASS success-test-present: success_test is set
    FAIL success-test-measurable: success_test has no number, number word, date, threshold, every/each, yes/no, or observable: test
    FAIL priorities: no priorities
    FAIL non-goals: no non-goals
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    FAIL no-blocking-unknown: open blocking unknowns: U1
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
    FAIL feasibility-resources: no resources listed
    PASS no-blocking-energy-unknown: no open blocking energy unknowns
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is not measurable
```

### U17 `u17-feature-name-re-argued-in-chat`

```text
perception: rubric 3, judgment agent 2, final 2
information: rubric 4, judgment agent 3, final 3
energy: rubric 3, judgment agent 3, final 3
weakest: perception
move: make the success test measurable
evidence:
  perception:
    PASS goal-present: goal is set
    PASS success-test-present: success_test is set
    FAIL success-test-measurable: success_test has no number, number word, date, threshold, every/each, yes/no, or observable: test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    FAIL no-blocking-unknown: open blocking unknowns: U2
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
    FAIL feasibility-resources: no resources listed
    FAIL no-blocking-energy-unknown: open blocking energy unknowns: U2
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is not measurable
```

### U18 `u18-picnic-headcount-and-rain-plan`

```text
perception: rubric 3, judgment agent 2, final 2
information: rubric 4, judgment agent 4, final 4
energy: rubric 4, judgment agent 4, final 4
weakest: perception
move: make the success test measurable
evidence:
  perception:
    PASS goal-present: goal is set
    PASS success-test-present: success_test is set
    FAIL success-test-measurable: success_test has no number, number word, date, threshold, every/each, yes/no, or observable: test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    FAIL no-blocking-unknown: open blocking unknowns: U2
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
    FAIL feasibility-resources: no resources listed
    PASS no-blocking-energy-unknown: no open blocking energy unknowns
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is not measurable
WARN O1 next-action-needs-approval: class external requires approval
```

### U19 `u19-two-rulers-and-one-chart-number`

```text
perception: rubric 4, judgment agent 3, final 3
information: rubric 4, judgment agent 2, final 2
energy: rubric 4, judgment agent 4, final 4
weakest: information
move: answer unknown U2
evidence:
  perception:
    PASS goal-present: goal is set
    PASS success-test-present: success_test is set
    PASS success-test-measurable: success_test has a number, number word, date, threshold, every/each, yes/no, or observable: test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    FAIL no-blocking-unknown: open blocking unknowns: U2
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
    FAIL feasibility-resources: no resources listed
    PASS no-blocking-energy-unknown: no open blocking energy unknowns
```

Lint exit 0:

```text
ok
```

### U20 `u20-kiln-left-on-and-no-checklist`

```text
perception: rubric 1, judgment agent 1, final 1
information: rubric 3, judgment agent 3, final 3
energy: rubric 4, judgment agent 3, final 3
weakest: perception
move: sharpen the goal
evidence:
  perception:
    FAIL goal-present: goal is empty
    FAIL success-test-present: success_test is empty
    FAIL success-test-measurable: success_test has no number, number word, date, threshold, every/each, yes/no, or observable: test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    FAIL three-facts: 2 facts (need at least 3)
    PASS sourced: 2/2 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    FAIL no-blocking-unknown: open blocking unknowns: U3
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
    FAIL feasibility-resources: no resources listed
    PASS no-blocking-energy-unknown: no open blocking energy unknowns
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is empty
```

