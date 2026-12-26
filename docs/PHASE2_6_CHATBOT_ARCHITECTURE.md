# Ask-the-Data reliability review

## Root causes recorded before implementation

A single local conversation sent the six supplied prompts in order through the existing hybrid.ask service with the configured Groq model. We inspected the planner, draft and rejection stage without recording credentials. Authentication succeeded.

| Prompt | Baseline result and cause |
|---|---|
| hi | PLAN had no social intent. check_plan converted clarify into a request for a measure. |
| Mumbai performance | Unlike the earlier success, this draft spelled out an inaccurate order count. validate_draft rejected it at line 192. |
| Mumbai loss | Passed, but the model generalized a negative average to each order. |
| Mumbai versus Hyderabad | Passed. The model left focus empty. |
| Priority | PLAN inherited just the previous pair. WRITE chose Bengaluru outside that pair and cited only D2. The focus check failed at line 178 before the missing financial citation check. |
| Mumbai volume sensitivity | The valid plan generated just one hypothetical total. WRITE spelled out the percentage and implied negative variable contribution. The numeric prose check rejected the draft at line 192. |

The original session retained five turns, sent three and lacked a durable structured summary, selected metric or scenario. The pronoun matcher missed “its”. Comparisons required distinct cities even for baseline versus scenario. A required financial reference and a real document ID cannot by themselves establish that a passage supports the claim. Free prose, focus and financial output shared a single point of failure.

The local LSA index uses topic filtering, a 0.13 threshold and at most five hits. Python executes allowlisted tools alongside retrieval. Groq receives JSON, with a 1,000 completion token limit and 18-second connection timeout. A model reviewer can err. The original catch-all obscured plan, lookup, draft and review failures. Manual retry consumes quota. The UI cooldown also discarded fast follow-ups. No change to historical calculations is needed.

## Local Phase 2.6 design

Streamlit sends screened questions to conversation.respond. The local social path handles greetings, thanks and help without retrieval or inference. The resolver normalizes cities and aliases, separates operating questions from sensitivities, and checks explicit scope, recent focus, selected metric, comparison pair and saved assumptions. A broad prioritization request uses the full launch network even after a two-city comparison. Missing scenario drivers or percentage changes prompt clarification.

### Evidence and generation

- The existing Groq planner, allowlisted metrics, parallel retrieval and reviewed prose remain available for general questions such as experiment interpretation, forecast methodology and cohorts. Failures identify the verification stage. Model-generated code is never executed.
- The financial path uses hash-verified aggregates and topic-filtered LSA retrieval. It requires the Cities passage, checks city deliveries, totals and per-delivery figures against that table and requires the CFO recommendation for prioritization. IDs link to the displayed records. A citation can support a block of related claims. Static projections use the observed baseline as evidence and identify the user-supplied assumptions separately.
- Python calculates, sorts and renders financial results with their periods and caveats. For a single scope, Groq interprets the question and drafts optional qualitative commentary. Its input omits exact values at writing time. Local restrictions and a separate review against actual results gate display.
- For comparisons, recommendations and sensitivities, Python constructs valid explanations using observed rankings, the sign of contribution and the change versus baseline. Groq selects an angle and subject in context. Python verifies the subject and allowed selection, and displays its own wording as AI-selected. The model cannot overwrite values, comparisons or source IDs. Invalid commentary is withheld with a notice. An unavailable provider cannot erase a verified calculation. General answers without sufficient support are withheld.
- Social messages use no calls. Constrained selections normally use one call, single-market explanations two and general analytical answers up to three. No automatic quota retries. Manual retry remains available for failed turns. The old client-side delay that lost follow-ups was removed. Rate limits may still apply.

### Sensitivity model

For independent percentage inputs o, f and r expressed as fractions, apply N′ = N(1+o), V′ = (V − Rr)(1+o), F′ = F(1+f), C′ = V′ − F′. R is aggregate baseline rider expense. Divide C′ by N′ before rounding. This assumes constant mix and rider cost per order except explicit rate changes. No extra capacity is modeled. Inputs range from −50% to +100%. Use “also” to apply an additional driver to a saved sensitivity. A new standalone change starts from observed data, avoiding compounding. Unsupported scopes require clarification.

### Session lifetime and limits

Each Streamlit session owns a 12-message-pair display window and a bounded summary containing the latest analytical state, up to four topic conclusions, a comparison pair, selected measure and the latest scenario when available. The service passes recent successful context, limited to three turns, and uses the summary when the visible analytical context expires. Clear chat resets both objects. Refresh and independent sessions start empty. No transcript database, cross-session restoration or credential storage in chat.

The input screen reduces exposure but is not a general-purpose personal-data detector. Use public analytics questions only. Aliases, percentages, scope changes and pronouns are constrained. Clarify unsupported questions. Free prose remains fallible, and the same model reviewing itself is not independent assurance.
