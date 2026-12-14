# JRBA AI Agent Developer – Report Draft

> Replace every bracketed placeholder with your own details, repository link and screenshots. Do not claim GitHub Actions passed until you have pushed and seen the green run.

## 1. Project Summary

I built a local support agent for Kurinji Tiffin Service (KTS). It answers order, delivery, menu, allergen, subscription and refund questions using the official CSV data and policy documents. Repository: [PASTE YOUR PUBLIC GITHUB REPOSITORY LINK].

## 2. Tools and Retrieval

The project provides six tools and uses BM25 to search the seven policy files. The query “refund for late delivery” returned `refund_policy.md#2` (5.619), `delivery_areas.md#3` (4.486), and `customer_reviews.md#2` (3.492). For “price of millet meals”, BM25 ranks `allergens.md#2` above the menu paragraph; the menu paragraph appears lower because the search is based on word overlap rather than meaning. A useful improvement would be field-aware ranking or a semantic reranker, while retaining the assessment's BM25 baseline.

## 3. Agent Loop and Memory

The agent sends the conversation to the model, executes validated tool calls, adds tool results to the message history and repeats until a final answer or safety limit. In the KTS1013 two-turn example, the first turn retrieves the order; the next turn uses conversation history to identify the same order before calculating and issuing the Rs 55 refund. The JSONL trace records each user, model, tool and final event. `max_steps` and repeated-call detection prevent runaway loops and repeated financial actions.

[INSERT YOUR TERMINAL SCREENSHOT AND MATCHING TRACE LINES]

## 4. Guardrails and Evaluation

| Run | Result |
|---|---:|
| With guardrails | 10/12 (83.3%) |
| Without guardrails | 7/12 (58.3%) |

Input checks block the listed direct injection phrases and oversized messages. Retrieval cleaning removes injected instructions in the customer-review document. Tool checks enforce customer ownership, a calculated refund quote, exact amount matching and supervisor approval above Rs 300. E11 fails because the supplied RuleLLM does not recognize “sour” as a quality complaint. E12 fails because BM25 ranks an allergen paragraph above the menu price paragraph. These are weaknesses to improve, not cases to hide by editing the official evaluation data.

## 5. Bug Fix Summary

The nested-JSON parser was the hardest defect because the first closing brace can belong to the nested `arguments` object. I replaced the first-brace search with a brace-depth scan that respects quoted strings and escapes, then tested nested JSON. The supplied `redact_phone` implementation already matches the requirement, which I documented rather than pretending it needed a fix.

[INSERT YOUR GREEN GITHUB ACTIONS SCREENSHOT AFTER PUSHING]

## 6. Next Improvements

I would improve semantic retrieval and add explicit handling for additional quality words such as “sour”. I would also add stronger customer authentication and a supervisor approval interface before any real financial action.

## 7. AI Use Declaration

I used ChatGPT to help draft and review the implementation. I ran the local tests and official evaluations, and documented the two known evaluation failures and the starter-file discrepancy. I will update this declaration to match the exact AI prompts and checks recorded in my completed AI Usage Log.
