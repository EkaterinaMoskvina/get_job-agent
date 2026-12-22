# Five mental models for product decisions

Adapted from the user's working guide based on Melissa Perri's *Escaping the Build Trap*.

## 1. Trace the value exchange

Describe the chain from a delivered change (output), through a user's action,
to a benefit for that user and a sustainable return for the owner (outcomes).
A release count measures effort. A saved search has value when it helps someone
find relevant openings with less effort. Ask who benefits, how often, and at
what cost. Include maintenance, added complexity and the opportunity forgone.
A feature with no benefit can have negative value. This is the build trap.

## 2. Separate what can change from what must be learned

External conditions include hiring demand, platform policies and employer response.
Observe and adapt to them. Internal constraints include workflow, incentives,
review steps and instrumentation. Find a change the team controls that can test
an assumption. Remove avoidable delay while preserving necessary safeguards.

## 3. Distinguish product, service and project

A product provides repeatable value. A service relies on human effort.
A project is a time-bound effort to deliver a change. Test an uncertain workflow
manually as a service, then automate repeated steps whose value is demonstrated.
Check the entire experience, including support and exceptions after automation.

## 4. Identify what drives the request

| Driver | Failure to watch for | Question |
| --- | --- | --- |
| Sales | A promise to one account consumes the roadmap | Who else has this recurring problem? |
| Vision | One person's intuition determines investment | What observation would disprove the idea? |
| Technology | Novelty substitutes for demand | What could the user achieve without this technology? |
| Product | Evidence links a user problem to an owner goal | What result would justify the next investment? |

Use these as diagnostic lenses. A strong opinion or contractual request can be
evidence of a constraint without proving demand for a particular solution.

## 5. Sort knowledge by uncertainty

| Knowledge | Treatment |
| --- | --- |
| Known knowns | Cite the source, date and scope of observations. Verify claimed requirements. |
| Known unknowns | Rank questions by their ability to reverse the decision. Test the most consequential one first. |
| Unknown knowns | Make tacit experience or intuition explicit as a hypothesis. Look for counterexamples. |
| Unknown unknowns | Look for surprises in open interviews, exceptions, abandoned steps and anomalous data. Record discoveries as they emerge. |

Distinguish a user's stated preference from a prediction about future behavior.
Record the preference faithfully and test the prediction separately.
