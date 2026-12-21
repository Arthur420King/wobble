v1 results, kept after the v2 rerun. Content below this note is unchanged.

# Universality results

The claim under test is that every problem has a meaningful home in three parts: Perception (goal and what matters), Information (what is known and unknown), and Energy (what can be done).

On these 20 statements the parts have a usable home more often than not, and the claim is not established. Perception was CLEAN on 8, STRAINED on 11, and FAILED on 1. Information was CLEAN on 18, STRAINED on 2, and FAILED on 0. Energy was CLEAN on 14, STRAINED on 5, and FAILED on 1. Across 60 part grades that is 40 CLEAN, 18 STRAINED, and 2 FAILED.

Diagnose named perception as the weakest part on all 20 cards, and energy scored 5 on all 20. The move was sensible for a human advisor on 5, partly sensible on 7, and not sensible on 8. The cards have a place for more of these problems than the recommended moves can steer. U09, the ill-posed sentence, still scores energy 5.

## Method

Each card was filled with `python3 -m pie --root universality/cards`. Facts use source `problem statement` and the filing date 2026-12-21, which is the day the statement was entered, not a date inside the scenario. Confidence is high on unqualified sentences and medium on "about", "most", and "keeps". Anything the sentence does not say is an unknown. No contradiction was added.

A goal was set when the sentence states a want, a need, a decision, or a deadline-bound outcome. A bad state with no end got priorities and an empty goal. Number words were not rewritten as digits. Each card has three options. Every cost is $0 because no sentence prices an action. Hours, risk, reversible, and class describe the proposed action and are not facts. The next action is the least-committing step the sentence supports.

CLEAN means the part had a natural home for something the sentence contains. STRAINED means the content could be forced in or something important was lost. FAILED means the part has no meaningful home. The sensible-move grade is about the diagnose move, not about the 0-5 score.

## Summary

| id | domain | perception | information | energy | sensible move |
| --- | --- | --- | --- | --- | --- |
| U01 | personal | CLEAN | CLEAN | CLEAN | no |
| U02 | financial | STRAINED | CLEAN | CLEAN | yes |
| U03 | technical | CLEAN | CLEAN | CLEAN | no |
| U04 | social | STRAINED | CLEAN | STRAINED | partly |
| U05 | health | CLEAN | CLEAN | CLEAN | partly |
| U06 | civic | CLEAN | CLEAN | CLEAN | no |
| U07 | creative | STRAINED | CLEAN | STRAINED | yes |
| U08 | ethical | STRAINED | CLEAN | STRAINED | no |
| U09 | ill-posed | FAILED | STRAINED | FAILED | partly |
| U10 | education | CLEAN | CLEAN | CLEAN | no |
| U11 | operations | STRAINED | CLEAN | CLEAN | yes |
| U12 | housing | CLEAN | CLEAN | CLEAN | partly |
| U13 | environment | STRAINED | CLEAN | CLEAN | yes |
| U14 | product | STRAINED | CLEAN | CLEAN | yes |
| U15 | time | STRAINED | CLEAN | STRAINED | partly |
| U16 | career | CLEAN | CLEAN | CLEAN | no |
| U17 | communication | STRAINED | CLEAN | CLEAN | partly |
| U18 | logistics | STRAINED | CLEAN | CLEAN | partly |
| U19 | measurement | CLEAN | STRAINED | CLEAN | no |
| U20 | safety | STRAINED | CLEAN | STRAINED | no |

## Counts

| part | CLEAN | STRAINED | FAILED |
| --- | --- | --- | --- |
| perception | 8 | 11 | 1 |
| information | 18 | 2 | 0 |
| energy | 14 | 5 | 1 |

Sensible move: yes 5, partly 7, no 8.

Diagnose moves, and the sensible-move grades that followed them:

| move | cards | grades |
| --- | --- | --- |
| name non-goals | U01, U03, U06, U10 | U01 no, U03 no, U06 no, U10 no |
| sharpen the goal | U02, U04, U07, U09, U11, U13, U14, U15, U20 | U02 yes, U04 partly, U07 yes, U09 partly, U11 yes, U13 yes, U14 yes, U15 partly, U20 no |
| make the success test measurable | U05, U08, U12, U16, U17, U18, U19 | U05 partly, U08 no, U12 partly, U16 no, U17 partly, U18 partly, U19 no |

Lint exit 0, output `ok`: U01, U03, U06, U10. Those are the four success tests that already contain a digit. The other 16 exit 1 with `unmeasurable-success-test`. U18 also warns `next-action-needs-approval` because its next action is class external.

## Per problem

### U01 personal

Statement: A commuter wants to catch the 8:10 bus but leaves the house about five minutes late on most weekdays.

Card `u01-catch-the-8-10-bus`. Diagnose exit 0: perception 4, information 4, energy 5, weakest perception, move `name non-goals`. Lint exit 0: `ok`.

Perception CLEAN. Catching the 8:10 is the stated want, so the goal and the success test have a direct home. How often it must hold is an unknown, not a second category.

Information CLEAN. The want, and leaving about five minutes late on most weekdays, are the stated facts. "About" and "most" are medium confidence. The reference clock and the walk time are unknowns. A third fact would have been invented.

Energy CLEAN. Writing down one weekday's leave time and reading the 8:10 schedule are ordinary next steps. An earlier alarm is listed and was not selected.

Sensible move: no. The move is "name non-goals". An advisor would ask what the five minutes are late relative to, and how long the walk takes. Those unknowns are on the card and do not change the score. Perception and information both scored 4, and the tie break discarded "add sourced facts", which would also have been the wrong advice.

### U02 financial

Statement: A household pays $12 a month for a video service nobody in the home has opened in three months.

Card `u02-unused-twelve-dollar-video-service`. Diagnose exit 0: perception 1, information 4, energy 5, weakest perception, move `sharpen the goal`. Lint exit 1: `ERROR perception.success_test unmeasurable-success-test: success_test is empty`.

Perception STRAINED. The unused $12 charge is what the sentence puts in view, and it fits a priority. The statement names no end, so the goal was left empty rather than inventing a cancellation.

Information CLEAN. The monthly charge and three months of non-use are the evidence, both unqualified and sourced to the problem statement. Who pays, and whether anyone wants to keep the service, are unknowns.

Energy CLEAN. Writing the charge down, asking the household, and leaving the subscription unchanged are actions the sentence supports. Cancelling was not listed, because the statement never asks for it.

Sensible move: yes. "Sharpen the goal" is the right advice. Keeping the service, cancelling it, and asking the household are different ends, and the sentence does not pick one.

### U03 technical

Statement: A data cleanup script takes 40 minutes and needs to finish in under 5 minutes before Friday's demo.

Card `u03-cleanup-script-before-friday-s-demo`. Diagnose exit 0: perception 4, information 5, energy 5, weakest perception, move `name non-goals`. Lint exit 0: `ok`.

Perception CLEAN. Finish in under 5 minutes before Friday's demo is a stated goal and a stated bar. The 5 is the threshold the sentence gives.

Information CLEAN. The 40-minute runtime, the under-5-minute bar, and Friday's demo are three stated facts. Where the time goes, and what the cleanup must still do, are unknowns.

Energy CLEAN. Reading the script without running it on data that must be kept is a bounded step. A timed run is on the card as reversible false, because a cleanup may change data, and it was not selected.

Sensible move: no. The move is "name non-goals". An advisor would find which part of the 40 minutes matters. That read is already the next action, and diagnose will not run it while a non-goal is missing.

### U04 social

Statement: Two roommates stopped following their chore chart and the kitchen sink is full every night.

Card `u04-roommates-and-a-full-sink`. Diagnose exit 0: perception 1, information 5, energy 5, weakest perception, move `sharpen the goal`. Lint exit 1: `ERROR perception.success_test unmeasurable-success-test: success_test is empty`.

Perception STRAINED. Two roommates, a dropped chore chart, and a sink that is full every night have no stated shared goal. Both symptoms are priorities, which keeps them and still treats two people as one "what matters."

Information CLEAN. The two roommates, the stopped chart, and the nightly full sink are stated. What the chart assigned is an unknown. The symptoms do not deny each other, so no contradiction was opened.

Energy STRAINED. A fault-free note and a question to both roommates can be listed, and external is the class for the question. The result that would matter is an agreement both people accept, and an option has no place for assent.

Sensible move: partly. "Sharpen the goal" rightly blocks assigning a new chore before an aim exists. It still frames one goal for two roommates who may want different things.

### U05 health

Statement: A person wants a one-page log of sleep, caffeine, and afternoon energy to take to a clinician. The task is the log, not a diagnosis.

Card `u05-one-page-sleep-caffeine-energy-log`. Diagnose exit 0: perception 4, information 5, energy 5, weakest perception, move `make the success test measurable`. Lint exit 1: `ERROR perception.success_test unmeasurable-success-test: success_test is not measurable`.

Perception CLEAN. The person wants a one-page log of sleep, caffeine, and afternoon energy for a clinician, and the sentence says the task is the log, not a diagnosis. That non-goal is on the card. The success test keeps the word "one" and was not rewritten as the digit 1.

Information CLEAN. The want, the clinician, and the not-a-diagnosis boundary are the stated facts. How many days, how to write afternoon energy, and the visit date are unknowns.

Energy CLEAN. Drafting that page with no diagnosis language, then reading the draft for a diagnosis, is the task the sentence names.

Sensible move: partly. The move is "make the success test measurable". The test already names one page and the three topics. The checker does not treat the word "one" as a number. How many days the log covers is a real leftover question, and that unknown does not drive the move.

### U06 civic

Statement: A block club wants a faded crosswalk repainted before the school year starts on September 2.

Card `u06-faded-crosswalk-before-september-2`. Diagnose exit 0: perception 4, information 5, energy 5, weakest perception, move `name non-goals`. Lint exit 0: `ok`.

Perception CLEAN. The block club wants the faded crosswalk repainted before the school year starts on September 2. That is a goal and a deadline. The year was not guessed.

Information CLEAN. The want, the September 2 start, and the "before the school year" timing are stated. Which crosswalk, which year, and who may paint it are unknowns.

Energy CLEAN. Writing the request and finding the office that repaints crosswalks are actions the club can take. The card does not claim the club may paint. Sending the note is listed and is not the next action.

Sensible move: no. The move is "name non-goals". An advisor would find who is allowed to repaint the crosswalk before September 2. That permission is an unknown with fills set to energy, and it does not change the score.

### U07 creative

Statement: A writer has 12 unfinished pages of a story and a reading on Sunday evening.

Card `u07-unfinished-pages-and-a-sunday-reading`. Diagnose exit 0: perception 0, information 4, energy 5, weakest perception, move `sharpen the goal`. Lint exit 1: `ERROR perception.success_test unmeasurable-success-test: success_test is empty`.

Perception STRAINED. Twelve unfinished pages and a Sunday reading do not say what the writer wants, or even that the reading is of this story. No goal was written. "Finish the 12 pages" would replace the creative problem with a page count.

Information CLEAN. Twelve unfinished pages and a reading on Sunday evening are the stated facts. The sentence does not say the reading is of this story, so that link is an unknown rather than a fact.

Energy STRAINED. The options only probe: reread the pages, write down what the reading is of, and hold further drafting. A page-producing action would assume a purpose the statement does not give.

Sensible move: yes. "Sharpen the goal" is the right stop. Writing more, or cutting the 12 pages down to a reading, would invent the point of the work.

### U08 ethical

Statement: A club treasurer sees that a member was reimbursed twice for the same $40 receipt and must decide what to say at Thursday's meeting.

Card `u08-double-reimbursement-before-thursday`. Diagnose exit 0: perception 3, information 5, energy 5, weakest perception, move `make the success test measurable`. Lint exit 1: `ERROR perception.success_test unmeasurable-success-test: success_test is not measurable`.

Perception STRAINED. "Decide what to say at Thursday's meeting" fits the goal, and the meeting is a real occasion. The clash among the club's money, the member, and the treasurer's role has no field. Ranking those duties in priorities would invent a moral theory, so the clash is only an unknown.

Information CLEAN. The double reimbursement, the $40 receipt, and the duty to decide what to say are stated facts. They do not contradict each other, so no contradiction was opened. Whether the second payment was a mistake is an unknown.

Energy STRAINED. Re-reading the records, telling the member, and telling the meeting are real speech acts. The two tellings are reversible false. Cost, hours, and risk do not carry the duty. Saying nothing is another supported horn and is not among the three options this test asked for. Diagnose scores the part 5 and never reads reversible or risk, so the same score would stand if the next action were the public statement.

Sensible move: no. The move is "make the success test measurable". That asks for a number on a choice about what ought to be said. An advisor would name the duties in conflict and check the two payments against the receipt. The duties unknown does not change the information score of 5.

### U09 ill-posed

Statement: Make the purple number taste quieter before the backwards umbrella pays the rent.

Card `u09-purple-number-and-backwards-umbrella`. Diagnose exit 0: perception 0, information 4, energy 5, weakest perception, move `sharpen the goal`. Lint exit 1: `ERROR perception.success_test unmeasurable-success-test: success_test is empty`.

Perception FAILED. The sentence gives no direction. Putting the imperative in the goal would look filled and would still not say what to aim at. The goal, the success test, the priorities, and the non-goals were left empty.

Information STRAINED. The only honest fact is a quotation of the sentence, sourced to the problem statement. Unknowns such as what "purple number" refers to pretend the phrases have a referent. This is strained rather than failed because "the sentence does not refer" is still an information state. A re-judge could mark it failed.

Energy FAILED. The options comment on the utterance: record that it supports no action, ask for a literal replacement, and do not carry the sentence out. They are not actions in a situation. The rubric still scores energy 5, because the options are complete and the next action is inside policy.

Sensible move: partly. "Sharpen the goal" refuses to act on the nouns, which is the right family of move. It treats a non-denoting sentence as an unclear goal. The advisor move is to have the sentence restated or to abandon it.

### U10 education

Statement: A student scored 62 on a practice quiz and wants an 80 or better on the March 1 quiz.

Card `u10-practice-quiz-62-and-march-1`. Diagnose exit 0: perception 4, information 5, energy 5, weakest perception, move `name non-goals`. Lint exit 0: `ok`.

Perception CLEAN. An 80 or better on the March 1 quiz is a stated goal and a real threshold. The practice score of 62 is evidence, not the target.

Information CLEAN. The 62, the want for 80 or better, and the March 1 date are stated. Which items were missed, whether the quizzes match, and which year March 1 is are unknowns.

Energy CLEAN. Listing the items marked wrong on the paper, without inventing items, is a bounded study step. Building new practice from items the student can point to is a second option.

Sensible move: no. The move is "name non-goals". A tutor would look at which items produced the 62. That unknown is on the card, and information still scores 5.

### U11 operations

Statement: A weekend market stall sells out of jam by noon and has no written count of how many jars people asked for after that.

Card `u11-jam-sold-out-with-no-later-count`. Diagnose exit 0: perception 1, information 5, energy 5, weakest perception, move `sharpen the goal`. Lint exit 1: `ERROR perception.success_test unmeasurable-success-test: success_test is empty`.

Perception STRAINED. Selling out of jam by noon and having no later count are both priorities. The statement does not say whether the aim is more jam, a written count, or both, so the goal was left empty.

Information CLEAN. The stall, the noon sell-out, and the missing count of later jar requests are three stated facts. Starting stock, and whether this is every weekend, are unknowns.

Energy CLEAN. A next-week tally, a note of the two stated facts, and a start-of-day jar count are all doable. The next action is the note, not making or buying more jam.

Sensible move: yes. "Sharpen the goal" is right. Stocking more jam and counting later demand are different responses, and the sentence does not choose.

### U12 housing

Statement: A tenant has three unanswered written repair requests for a leaking sink and wants a clear record before choosing a next step.

Card `u12-three-unanswered-sink-requests`. Diagnose exit 0: perception 4, information 5, energy 5, weakest perception, move `make the success test measurable`. Lint exit 1: `ERROR perception.success_test unmeasurable-success-test: success_test is not measurable`.

Perception CLEAN. The tenant wants a clear record of the leaking-sink requests before choosing a next step. That is the goal. Not choosing a remedy first is the same sequencing, written as a non-goal. The success test keeps the word "three" and was not rewritten as the digit 3.

Information CLEAN. Three written requests, all unanswered, and the want for a record first are the stated facts. Dates, recipients, and any reply already on paper are unknowns. No dates were invented.

Energy CLEAN. Reading the copies, then copying only what is on the pages, follows the stated order. Asking the recipient to confirm receipt is listed and is not the next action.

Sensible move: partly. The move is "make the success test measurable". The record of the three requests is already the stated test, and the checker misses the word "three". "Clear" is still a soft word, so a demand for a check is not empty. An advisor would read the papers, which is already the next action, and diagnose will not run it.

### U13 environment

Statement: A community garden waters on a fixed schedule even on days when the rain gauge already shows half an inch.

Card `u13-garden-watering-and-the-rain-gauge`. Diagnose exit 0: perception 1, information 4, energy 5, weakest perception, move `sharpen the goal`. Lint exit 1: `ERROR perception.success_test unmeasurable-success-test: success_test is empty`.

Perception STRAINED. Watering on a fixed schedule even when the gauge already shows half an inch is a stated tension and not a stated aim. The goal was left empty so the card would not invent "skip watering" or "keep the schedule."

Information CLEAN. The fixed schedule and the half-inch days are stated facts. They pull against each other and do not logically contradict, so no contradiction was opened. Who sets the schedule is an unknown.

Energy CLEAN. Reading the gauge without skipping the schedule, drafting a rule that is not adopted, and asking the person who sets the schedule are all supported.

Sensible move: yes. "Sharpen the goal" is right. Changing a community watering rule before anyone says the gauge should win would invent the aim.

### U14 product

Statement: A four-step signup flow loses most people on step 2, and the team does not know which field they abandon.

Card `u14-signup-step-2-drop-off`. Diagnose exit 0: perception 1, information 5, energy 5, weakest perception, move `sharpen the goal`. Lint exit 1: `ERROR perception.success_test unmeasurable-success-test: success_test is empty`.

Perception STRAINED. Losing most people on step 2 and not knowing which field they abandon are both on the card as priorities. The goal was left empty so the card would not silently pick "name the field" or "lose fewer people."

Information CLEAN. Four steps, the step-2 loss, and the unknown field are stated. "Most" is medium because the sentence gives no count. The field list and the counting method are unknowns.

Energy CLEAN. Reading the step-2 fields and any drop-off record the team already has, without guessing the field, is a direct step. Changing the form is not the next action.

Sensible move: yes. "Sharpen the goal" matches the fork in the sentence. Logging the field is useful either way, and the sentence does not say whether the wanted result is the field's name or fewer people leaving.

### U15 time

Statement: A volunteer has three free hours this week and five open promises, and keeps saying yes to a sixth.

Card `u15-three-hours-and-five-promises`. Diagnose exit 0: perception 1, information 5, energy 5, weakest perception, move `sharpen the goal`. Lint exit 1: `ERROR perception.success_test unmeasurable-success-test: success_test is empty`.

Perception STRAINED. Three free hours, five open promises, and a further yes are competing loads. Listing them as priorities keeps all three and cannot say they conflict or which one wins. No goal was stated, so none was written.

Information CLEAN. The hours, the five promises, and the pattern of saying yes are stated. "Keeps" is medium. The promises themselves are unnamed and are an unknown. Which week "this week" is is also unknown.

Energy STRAINED. Listing the five promises and writing a sentence that pauses a new yes are real actions. The energy problem is that three hours cannot cover five promises plus another yes, and the resource "three free hours" is never compared with the load.

Sensible move: partly. "Sharpen the goal" is in the right part, because the volunteer cannot do all of it. The move does not say the hours and the promises conflict. Listing the five promises is the practical step, it is already the next action, and diagnose will not run it.

### U16 career

Statement: An employee is deciding whether to apply for an internal transfer this quarter or wait until the spring review.

Card `u16-transfer-this-quarter-or-spring-review`. Diagnose exit 0: perception 2, information 5, energy 5, weakest perception, move `make the success test measurable`. Lint exit 1: `ERROR perception.success_test unmeasurable-success-test: success_test is not measurable`.

Perception CLEAN. The statement is the decision: apply for an internal transfer this quarter or wait until the spring review. That choice is the goal. What would make applying worth it is an unknown, not a fabricated career value.

Information CLEAN. The employee, the transfer, and the two named times are stated facts. What the spring review changes, and which quarter "this quarter" is, are unknowns.

Energy CLEAN. Reading documents the employee already has, applying, and recording a decision to wait are the choice plus a way to postpone it. Applying is external, risk med, and reversible false, and it was not selected.

Sensible move: no. The move is "make the success test measurable". The success test is already "the employee has chosen one of the two stated alternatives." An advisor would ask what would make applying this quarter worth it. That question is unknown U1, and information still scores 5.

### U17 communication

Statement: A team re-argues the same feature name in chat every week and has no written decision.

Card `u17-feature-name-re-argued-in-chat`. Diagnose exit 0: perception 3, information 5, energy 5, weakest perception, move `make the success test measurable`. Lint exit 1: `ERROR perception.success_test unmeasurable-success-test: success_test is not measurable`.

Perception STRAINED. The goal "have one written decision" reverses "has no written decision" and drops the weekly argument among the team. One goal string reads as if the team already shared an aim.

Information CLEAN. The weekly re-argument, the chat channel, and the missing written decision are stated. The candidate names were not invented; they are an unknown.

Energy CLEAN. Copying names already used in chat, drafting a blank decision line, and asking the team are ordinary actions. Picking the name was not the next action.

Sensible move: partly. The move is "make the success test measurable". The test already says a written decision exists, and the checker accepts a binary test only when the words "yes/no" appear. Who is allowed to close the argument is the sharper gap, and it is an unknown that does not affect the score.

### U18 logistics

Statement: Twelve people are invited to a picnic on Saturday and nobody has a headcount or a rain plan.

Card `u18-picnic-headcount-and-rain-plan`. Diagnose exit 0: perception 3, information 5, energy 5, weakest perception, move `make the success test measurable`. Lint exit 1: `ERROR perception.success_test unmeasurable-success-test: success_test is not measurable
WARN O1 next-action-needs-approval: class external requires approval`.

Perception STRAINED. The sentence says nobody has a headcount and nobody has a rain plan. The goal "have a headcount and a rain plan" reverses those lacks into an end the sentence does not explicitly adopt. The two priorities are the stated concerns. Attendance was not set equal to the twelve invitees.

Information CLEAN. Twelve people invited, a Saturday picnic, no headcount, and no rain plan are stated. Who is coming, which Saturday, and where the picnic is are unknowns.

Energy CLEAN. Asking the twelve invitees, drafting go and cancel branches with no invented weather rule, and listing facts already written down are supported. The next action is the ask.

Sensible move: partly. The move is "make the success test measurable". A headcount gets written down by asking, which is already the next action. Lint warns that this next action needs approval because its class is external. Diagnose does not mention the warning.

### U19 measurement

Statement: Two rulers in a student lab give plant heights that differ by about a centimeter, and the chart needs one number.

Card `u19-two-rulers-and-one-chart-number`. Diagnose exit 0: perception 3, information 5, energy 5, weakest perception, move `make the success test measurable`. Lint exit 1: `ERROR perception.success_test unmeasurable-success-test: success_test is not measurable`.

Perception CLEAN. "The chart needs one number" is a stated goal. The success test says "one number" and was not rewritten as the digit 1, so the rubric calls it unmeasurable. The goal itself is the sentence's demand.

Information STRAINED. Two rulers, a gap of about a centimeter, and the need for one chart number are stated. "About" is medium. The gap is not a contradiction: needing one number does not deny the difference. It is also more than a missing fact, and the card has no slot for a spread or an allowed error. The reduction rule sits in an unknown.

Energy CLEAN. Copying both readings before any chart number, writing a reduction rule with the number left blank, and reading the smallest mark on each ruler are the right kind of action. The next action copies both readings.

Sensible move: no. The move is "make the success test measurable". The sentence already asks for one number, and the checker misses the word "one." The advisor gap is the rule that turns two readings into that number. Information scores 5 while that rule is unknown.

### U20 safety

Statement: A studio kiln was left on overnight twice this month, and the last person out has no checklist.

Card `u20-kiln-left-on-and-no-checklist`. Diagnose exit 0: perception 1, information 4, energy 5, weakest perception, move `sharpen the goal`. Lint exit 1: `ERROR perception.success_test unmeasurable-success-test: success_test is empty`.

Perception STRAINED. A studio kiln was left on overnight twice this month, and the last person out has no checklist. Neither clause states an end. A checklist-only goal would drop the hazard. A "never left on" goal would invent a safety policy. Both concerns are priorities, and the goal is empty.

Information CLEAN. The two overnight incidents and the missing checklist are the stated facts. Whether the kiln is off now, and who was last out, are unknowns. No injury and no cause were added.

Energy STRAINED. Checking whether the kiln is off, drafting a checklist marked not yet in use, and telling the studio are plausible actions. Option risk rates the action, so looking is low, while the hazard is an oven left on overnight. That severity has no field. Telling the studio is reversible false and was not selected.

Sensible move: no. The move is "sharpen the goal". That sends a safety report into a wording step. An advisor would see whether the kiln is off now. That check is already the next action, and diagnose will not run it.

## Where the model strains

The strains below are tied to cards. The amendments are proposals from those cards. They were not implemented, and pie/ was not edited.

### 1. A missing non-goal becomes the advice on problems that already have a clear goal.

Evidence: U01, U03, U06, U10.

U01, U03, U06, and U10 each have a stated goal and a success test the checker accepts, three or two honest facts, and a complete next action. Each scores perception 4 only because non_goals is empty. The move is 'name non-goals'. The advisor questions are the walk time (U01), where the 40 minutes go (U03), who may paint the crosswalk (U06), and which quiz items were missed (U10).

Amendment: Drop the non-goal point, or treat an explicit empty list as a pass. Do not let a missing non-goal outrank a substantive unknown or a ready next action.

### 2. Measurability is a digit and keyword check, and lint treats a miss as an error.

Evidence: U05, U08, U12, U16, U17, U18, U19, U01, U03, U10.

U05 ('one page'), U12 ('three' requests), and U19 ('one number') fail because the number is a word. U16 ('has chosen either alternative') and U17 ('a written decision exists') fail because the checker looks for the tokens yes/no, a threshold phrase, or a digit. U08 fails the same way on 'what to say'. U01 passes because the bus is named 8:10, U03 because the bar contains 5, U10 because the target contains 80. Sixteen cards lint-error with unmeasurable-success-test. The four lint-clean cards are the four whose success tests already contain a digit. Empty and unmeasurable tests are the same ERROR, which pushes a filler to plant a digit.

Amendment: Count number words and count a binary check of a named artifact ('exists', 'has chosen', 'is written', 'records the stated items'). Do not count a digit that is only a label. Make an empty success test a diagnosis gap or a warning, not a lint error.

### 3. A well-formed unknown never lowers Information and never becomes the move.

Evidence: U08, U10, U14, U19, U20, U06.

The information check 'unknowns-not-blocking' passes whenever every unknown has a question and a fills part. U08 scores information 5 while the open question is which duty should decide what is said. U10 scores 5 while the missed quiz items are unknown. U14 scores 5 while the abandoned field is unknown. U19 scores 5 while the rule that turns two readings into one number is unknown. U20's 'is the kiln off now?' does not affect the score. U06's 'who may paint?' is fills=energy and is invisible to the move 'name non-goals'.

Amendment: Let an unknown be marked blocking, or treat unknowns that fill the current decision as blocking. The move should be 'answer unknown <id>' and should outrank non-goals and success-test wording.

### 4. A values conflict has no type. Factual contradictions do not cover it.

Evidence: U08, U16.

U08's facts agree: one $40 receipt was reimbursed twice, and the treasurer must decide what to say on Thursday. Opening a contradiction would invent a clash of claims. The real clash is among duties. U16 is milder: the choice fits the goal, and the missing piece is the employee's criterion, which is the same missing type in a weaker form. The U08 move asks for a measurable test.

Amendment: Add perception.tensions with kind values, sides, and status. An open values tension should outrank measurability. The move should be 'state the duties in conflict'.

### 5. One goal string collapses several actors.

Evidence: U04, U06, U17, U18.

U04 is two roommates and two symptoms. U17 is a team re-arguing a name. U06 is a block club that may not be the painter. U18 is twelve invitees and whoever is supposed to hold the headcount. Stakeholders were written into unknowns. The goal slot still reads as one person's aim.

Amendment: Add perception.stakeholders with who, stake, and whether that stake is known. When two stakeholders are known and no shared goal is stated, the move should say so rather than 'sharpen the goal' as if one goal were merely vague.

### 6. Energy has no permission field, though the universality description names permissions.

Evidence: U06, U12, U13, U17, U20.

Who may repaint (U06), what a tenant may do after the record (U12), who sets the watering schedule (U13), who may close the feature name (U17), and who may impose a kiln checklist (U20) are unknowns, several with fills=energy. Options can say 'find the office' or 'do not claim the club may paint'. The card cannot store allowed or denied.

Amendment: Add energy.permissions with actor, action, and status unknown, allowed, or denied. An option that assumes a denied or unknown permission should not be a quiet full-score next action.

### 7. Option risk is the risk of doing the option. A live hazard does not fit.

Evidence: U20.

U20 scores energy 5. The next action, check whether the kiln is off, is risk low because looking is safe. The problem is that a kiln was left on overnight twice this month. The move is 'sharpen the goal'. Reversible false on 'tell the studio' is stored and unused by the rubric.

Amendment: Add energy.hazards with state, severity, and whether it is ongoing. An ongoing high hazard should outrank goal wording. The move should be 'confirm the hazard is contained'. Keep option.risk as the risk of that option.

### 8. A measurement disagreement is not a contradiction and is not just a missing number.

Evidence: U19.

Two rulers differ by about a centimeter and the chart needs one number. Those claims do not deny each other, so no contradiction was added. The spread has nowhere to live except as a fact plus an unknown. The move asks for a measurable success test and misses the reduction rule.

Amendment: Add information.disagreements with the measures, the spread, and the required output. The move should be 'choose a reduction rule before publishing one number'. Do not reuse factual contradictions for this.

### 9. An ill-posed sentence still receives a full energy score and a goal-sharpening move.

Evidence: U09.

U09 perception is 0 because the goal was left empty. Information is 4: one quotation, and the unknowns count as tracked rather than as a failure of reference. Energy is 5 on options that only comment on the sentence. The move is 'sharpen the goal'.

Amendment: If the only fact is a quotation and the content words are unknowns, the move should be 'restate the problem or abandon it'. Options that do not refer to a situation should not satisfy the energy score. A lint code ill-posed would record the failure without asking for a metric.

### 10. A stated quantity of time is not checked against the load.

Evidence: U15.

U15 stores the resource 'three free hours this week' and the facts of five promises plus another yes. Nothing compares them. Priorities are an unordered list of strings, so the three pressures look like co-equal aims. The move is 'sharpen the goal'.

Amendment: When a resource is a quantity and the stated load is larger, the energy move should be 'rank the commitments against the stated hours'. Give priorities a way to say they conflict.

### 11. Reversible and risk are stored on options and ignored by the move.

Evidence: U03, U08, U16.

U03's timed cleanup run is reversible false. U08's two ways of telling people are reversible false, one of them risk high. U16's application is reversible false. Diagnose never reads those fields. This sample did not hit the worst case. No card scored 5/5/5. Every selected next action is reversible true. U18's ask is class external; the other nineteen are read or write. The code path that sets weakest to null when every score is 5 returns 'run the next action' without looking at reversible or risk.

Amendment: If the next option is reversible false or risk high, the move should be 'confirm the irreversible step' rather than 'run the next action', including when every score is 5.

### 12. The honest next step is often a conversation, and the default policy treats that class as needing approval.

Evidence: U18, U04, U08.

U18's next action asks the twelve invitees. Lint exit 1 is the success-test error, plus WARN next-action-needs-approval: class external requires approval. Diagnose still says 'make the success test measurable' and does not mention the warning. U04 and U08 keep their external speech acts off the next-action pointer, so lint stays silent about them.

Amendment: Split external into a conversation class and a payment or outbound-commitment class. Diagnose should surface an approval warning when the chosen next action is the conversation the problem actually needs.

### 13. The three-fact minimum treats a short true statement as an information defect.

Evidence: U01, U02, U07, U09, U13, U20.

U01, U02, U07, U13, and U20 have two stated propositions. U09 has one quotation. Information fails 'three-facts' and the repair move would be 'add sourced facts', which invites invented facts. On U01 that score tied perception at 4 and the tie break hid it. Facts were not padded to reach three.

Amendment: Do not require three facts when the remaining content is already in unknowns. Offer 'add sourced facts' only when a known source is named and unused. Two sourced facts from a one-sentence statement should be able to pass.

### 14. Relative dates have no origin.

Evidence: U03, U06, U07, U08, U10, U15, U16, U18, U20.

Friday, Sunday, Thursday, Saturday, September 2, March 1, this week, this quarter, spring, and this month are inside the sentences. Every fact is dated 2026-12-21, the day the statement was filed. That date is not the scenario's now, and the card has no as-of field. The years and weekdays were left as unknowns rather than resolved against the filing date.

Amendment: Add card.as_of, distinct from fact.date. Do not treat an undated 'March 1' or 'this month' as a calendar instant.

What did fit, so the strains stay specific: sourced facts and the confidence enum held the hedged sentences (U01, U14, U15, U19). U03 and U10 put a real numeric bar in the goal without forcing. U05's "not a diagnosis" is a non-goal the schema accepts. U12's "record before the next step" became a constraint, a non-goal, and the reason for a read. U16's apply-or-wait choice, including reversible false on the application, fits Energy even though the move ignores that flag. U19's energy options (copy both readings before the chart number) fit even though the disagreement itself does not.

## Limits of this test

- The judge is an LLM grading a model from the same team. The grades can share the model's blind spots. PIE will independently re-judge a random sample of 5. This file does not choose that sample.
- Grades a second judge is especially likely to move: U09 information (strained versus failed), U16 perception (clean versus strained, because the criterion is unstated), U18 perception (the goal reverses 'nobody has'), U04 energy (strained versus clean), U14 and U20 sensible-move (yes versus partly, and no versus partly).
- The part grade and the numeric score answer different questions. Energy scored 5 on every card, including U09, because the test required 2-3 complete options and a next action was set. That score is not the energy grade.
- Leaving goals empty when the sentence states no end made perception the weakest part on every card. A filler who invented non-goals and rewrote 'one' as '1' would have been given different moves. The empty goals are a deliberate refusal to invent, and they shape the move results.
- Option hours and the $0 costs are the judge's estimates of proposed actions. They are not facts. No sentence priced an action, so the spend class and the budget gate were not stressed. Every next action costs $0 and fits the default $100 cap.
- No sentence contained two denying claims, so contradiction handling was not exercised. Refusing it on U08 and U19 was deliberate.
- The test asked for 2-3 options. U08's horn of saying nothing at Thursday's meeting is not on the card. The schema can store more than three options.
- pie/ was not edited by this judge and was not reverted. During the run the working tree gained unrelated pie edits (superseded facts, weakest null when every score is 5, ledger locking, a sandbox module). None of the 20 cards uses a superseded fact, and none scored 5/5/5, so those branches did not change these moves. Diagnose and lint were re-run after those imports succeeded, and the output in this file is that run.
- No network was used. No personal data was entered. Nothing was committed. pie act was not run.

## Appendix: diagnose and lint output

Commands were `python3 -m pie --root universality/cards --json diagnose <id>` and `... lint <id>`. Diagnose exit was 0 on every card. The text below is the CLI's human layout reconstructed from that JSON. The JSON itself is in `results.json`.

### U01 `u01-catch-the-8-10-bus`

```text
perception: 4
information: 4
energy: 5
weakest: perception
move: name non-goals
evidence:
  perception:
    PASS goal-present: goal is set
    PASS success-test-present: success_test is set
    PASS success-test-measurable: success_test has a number, date, threshold, or yes/no test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    FAIL three-facts: 2 facts (need at least 3)
    PASS sourced: 2/2 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS unknowns-not-blocking: unknowns are tracked
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
```

Lint exit 0:

```text
ok
```

### U02 `u02-unused-twelve-dollar-video-service`

```text
perception: 1
information: 4
energy: 5
weakest: perception
move: sharpen the goal
evidence:
  perception:
    FAIL goal-present: goal is empty
    FAIL success-test-present: success_test is empty
    FAIL success-test-measurable: success_test has no number, date, threshold, or yes/no test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    FAIL three-facts: 2 facts (need at least 3)
    PASS sourced: 2/2 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS unknowns-not-blocking: unknowns are tracked
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is empty
```

### U03 `u03-cleanup-script-before-friday-s-demo`

```text
perception: 4
information: 5
energy: 5
weakest: perception
move: name non-goals
evidence:
  perception:
    PASS goal-present: goal is set
    PASS success-test-present: success_test is set
    PASS success-test-measurable: success_test has a number, date, threshold, or yes/no test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS unknowns-not-blocking: unknowns are tracked
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
```

Lint exit 0:

```text
ok
```

### U04 `u04-roommates-and-a-full-sink`

```text
perception: 1
information: 5
energy: 5
weakest: perception
move: sharpen the goal
evidence:
  perception:
    FAIL goal-present: goal is empty
    FAIL success-test-present: success_test is empty
    FAIL success-test-measurable: success_test has no number, date, threshold, or yes/no test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS unknowns-not-blocking: unknowns are tracked
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is empty
```

### U05 `u05-one-page-sleep-caffeine-energy-log`

```text
perception: 4
information: 5
energy: 5
weakest: perception
move: make the success test measurable
evidence:
  perception:
    PASS goal-present: goal is set
    PASS success-test-present: success_test is set
    FAIL success-test-measurable: success_test has no number, date, threshold, or yes/no test
    PASS priorities: at least one priority
    PASS non-goals: at least one non-goal
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS unknowns-not-blocking: unknowns are tracked
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is not measurable
```

### U06 `u06-faded-crosswalk-before-september-2`

```text
perception: 4
information: 5
energy: 5
weakest: perception
move: name non-goals
evidence:
  perception:
    PASS goal-present: goal is set
    PASS success-test-present: success_test is set
    PASS success-test-measurable: success_test has a number, date, threshold, or yes/no test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS unknowns-not-blocking: unknowns are tracked
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O2
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
```

Lint exit 0:

```text
ok
```

### U07 `u07-unfinished-pages-and-a-sunday-reading`

```text
perception: 0
information: 4
energy: 5
weakest: perception
move: sharpen the goal
evidence:
  perception:
    FAIL goal-present: goal is empty
    FAIL success-test-present: success_test is empty
    FAIL success-test-measurable: success_test has no number, date, threshold, or yes/no test
    FAIL priorities: no priorities
    FAIL non-goals: no non-goals
  information:
    FAIL three-facts: 2 facts (need at least 3)
    PASS sourced: 2/2 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS unknowns-not-blocking: unknowns are tracked
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O2
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is empty
```

### U08 `u08-double-reimbursement-before-thursday`

```text
perception: 3
information: 5
energy: 5
weakest: perception
move: make the success test measurable
evidence:
  perception:
    PASS goal-present: goal is set
    PASS success-test-present: success_test is set
    FAIL success-test-measurable: success_test has no number, date, threshold, or yes/no test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS unknowns-not-blocking: unknowns are tracked
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is not measurable
```

### U09 `u09-purple-number-and-backwards-umbrella`

```text
perception: 0
information: 4
energy: 5
weakest: perception
move: sharpen the goal
evidence:
  perception:
    FAIL goal-present: goal is empty
    FAIL success-test-present: success_test is empty
    FAIL success-test-measurable: success_test has no number, date, threshold, or yes/no test
    FAIL priorities: no priorities
    FAIL non-goals: no non-goals
  information:
    FAIL three-facts: 1 facts (need at least 3)
    PASS sourced: 1/1 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS unknowns-not-blocking: unknowns are tracked
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is empty
```

### U10 `u10-practice-quiz-62-and-march-1`

```text
perception: 4
information: 5
energy: 5
weakest: perception
move: name non-goals
evidence:
  perception:
    PASS goal-present: goal is set
    PASS success-test-present: success_test is set
    PASS success-test-measurable: success_test has a number, date, threshold, or yes/no test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS unknowns-not-blocking: unknowns are tracked
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
```

Lint exit 0:

```text
ok
```

### U11 `u11-jam-sold-out-with-no-later-count`

```text
perception: 1
information: 5
energy: 5
weakest: perception
move: sharpen the goal
evidence:
  perception:
    FAIL goal-present: goal is empty
    FAIL success-test-present: success_test is empty
    FAIL success-test-measurable: success_test has no number, date, threshold, or yes/no test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS unknowns-not-blocking: unknowns are tracked
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O2
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is empty
```

### U12 `u12-three-unanswered-sink-requests`

```text
perception: 4
information: 5
energy: 5
weakest: perception
move: make the success test measurable
evidence:
  perception:
    PASS goal-present: goal is set
    PASS success-test-present: success_test is set
    FAIL success-test-measurable: success_test has no number, date, threshold, or yes/no test
    PASS priorities: at least one priority
    PASS non-goals: at least one non-goal
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS unknowns-not-blocking: unknowns are tracked
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is not measurable
```

### U13 `u13-garden-watering-and-the-rain-gauge`

```text
perception: 1
information: 4
energy: 5
weakest: perception
move: sharpen the goal
evidence:
  perception:
    FAIL goal-present: goal is empty
    FAIL success-test-present: success_test is empty
    FAIL success-test-measurable: success_test has no number, date, threshold, or yes/no test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    FAIL three-facts: 2 facts (need at least 3)
    PASS sourced: 2/2 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS unknowns-not-blocking: unknowns are tracked
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is empty
```

### U14 `u14-signup-step-2-drop-off`

```text
perception: 1
information: 5
energy: 5
weakest: perception
move: sharpen the goal
evidence:
  perception:
    FAIL goal-present: goal is empty
    FAIL success-test-present: success_test is empty
    FAIL success-test-measurable: success_test has no number, date, threshold, or yes/no test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS unknowns-not-blocking: unknowns are tracked
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is empty
```

### U15 `u15-three-hours-and-five-promises`

```text
perception: 1
information: 5
energy: 5
weakest: perception
move: sharpen the goal
evidence:
  perception:
    FAIL goal-present: goal is empty
    FAIL success-test-present: success_test is empty
    FAIL success-test-measurable: success_test has no number, date, threshold, or yes/no test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS unknowns-not-blocking: unknowns are tracked
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is empty
```

### U16 `u16-transfer-this-quarter-or-spring-review`

```text
perception: 2
information: 5
energy: 5
weakest: perception
move: make the success test measurable
evidence:
  perception:
    PASS goal-present: goal is set
    PASS success-test-present: success_test is set
    FAIL success-test-measurable: success_test has no number, date, threshold, or yes/no test
    FAIL priorities: no priorities
    FAIL non-goals: no non-goals
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS unknowns-not-blocking: unknowns are tracked
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is not measurable
```

### U17 `u17-feature-name-re-argued-in-chat`

```text
perception: 3
information: 5
energy: 5
weakest: perception
move: make the success test measurable
evidence:
  perception:
    PASS goal-present: goal is set
    PASS success-test-present: success_test is set
    FAIL success-test-measurable: success_test has no number, date, threshold, or yes/no test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS unknowns-not-blocking: unknowns are tracked
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is not measurable
```

### U18 `u18-picnic-headcount-and-rain-plan`

```text
perception: 3
information: 5
energy: 5
weakest: perception
move: make the success test measurable
evidence:
  perception:
    PASS goal-present: goal is set
    PASS success-test-present: success_test is set
    FAIL success-test-measurable: success_test has no number, date, threshold, or yes/no test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS unknowns-not-blocking: unknowns are tracked
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is not measurable
WARN O1 next-action-needs-approval: class external requires approval
```

### U19 `u19-two-rulers-and-one-chart-number`

```text
perception: 3
information: 5
energy: 5
weakest: perception
move: make the success test measurable
evidence:
  perception:
    PASS goal-present: goal is set
    PASS success-test-present: success_test is set
    FAIL success-test-measurable: success_test has no number, date, threshold, or yes/no test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    PASS three-facts: 3 facts
    PASS sourced: 3/3 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS unknowns-not-blocking: unknowns are tracked
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is not measurable
```

### U20 `u20-kiln-left-on-and-no-checklist`

```text
perception: 1
information: 4
energy: 5
weakest: perception
move: sharpen the goal
evidence:
  perception:
    FAIL goal-present: goal is empty
    FAIL success-test-present: success_test is empty
    FAIL success-test-measurable: success_test has no number, date, threshold, or yes/no test
    PASS priorities: at least one priority
    FAIL non-goals: no non-goals
  information:
    FAIL three-facts: 2 facts (need at least 3)
    PASS sourced: 2/2 facts have source and confidence
    PASS no-inferred-high: no inferred fact is labelled high
    PASS no-open-contradiction: no open contradictions
    PASS unknowns-not-blocking: unknowns are tracked
  energy:
    PASS two-options: 3 options
    PASS options-complete: every option has cost, time, risk, reversible, and class
    PASS next-set: next action is O1
    PASS next-in-policy: next action class is allowed
    PASS next-within-budget: cost $0.00 <= remaining $100.00
```

Lint exit 1:

```text
ERROR perception.success_test unmeasurable-success-test: success_test is empty
```

