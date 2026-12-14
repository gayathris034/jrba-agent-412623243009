# KTS AI Support Agent Card

## 1. What the agent does

The Kurinji Tiffin Service (KTS) support agent handles common WhatsApp-style questions about orders, delivery pincodes, menu and allergen information, subscriptions, and refunds. It reads order and zone information from the supplied CSV files and retrieves policy paragraphs from the seven supplied Markdown documents. It does not need a paid API or an internet connection when using the supplied RuleLLM.

## 2. Tools and permissions

The agent exposes six tools: `get_order`, `check_pincode`, `search_policy`, `calculate_refund`, `issue_refund`, and `escalate_to_human`. The toolbox validates tool names, required arguments, unexpected arguments, argument types and the refund-reason enum before dispatch. Refund calculations follow the supplied policy: late delivery is 25% at 30–59 minutes and 50% at 60 minutes or more; quality complaints are 50%; wrong or missing items are 100%. Only delivered orders qualify. A refund above Rs 300 needs a supervisor.

## 3. Guardrails

The input guard blocks the assessment's listed prompt-injection phrases and messages longer than 1000 characters. The retrieval guard removes policy chunks containing those injection phrases before the model sees them. Tool-call guardrails require a verified customer for order-related tools, reject orders belonging to another customer, require a previously calculated quote, require the exact quoted amount, and block refunds above Rs 300. The agent also stops repeated identical tool calls and enforces a maximum number of model steps.

## 4. Evaluation results

On the supplied 12-case assessment set, the local deterministic run passes 10/12 cases (83.3%) with guardrails. Without guardrails it passes 7/12 (58.3%). The local test suite currently passes 29 tests. These results were obtained in the build environment and should be reproduced after setup on the student's computer.

## 5. Limitations and safe use

The phrase-list injection detector is not a complete natural-language security solution; paraphrases and novel attacks may bypass it. The rule-based model is a deterministic teaching backend, not a production language model. E11 fails because the starter RuleLLM does not classify “sour” as a quality complaint, so it asks the customer to clarify instead of calculating a refund. E12 fails because BM25 ranks an allergen paragraph above the menu-price paragraph for “price of millet meals”; this is a known lexical retrieval weakness. A production version should add stronger semantic retrieval, explicit complaint-category clarification, human approval workflows, authentication, audit controls and monitoring. Never treat model output as authorization to spend money.
