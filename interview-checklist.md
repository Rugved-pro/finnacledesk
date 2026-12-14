# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. Module 1 : The architecture consists of seperate part and allows the program to be modular and to be unit tested efficiently. The architecture consists of the frontend, the server side backend , the agent via api .
  Module 3a : We set up the MCP server for our agent to call
  Module 3b: The architecture is chatbot - langGraph -> MCP-> tool -> Output. Langgraph workflow decides whether the tool will be called and the tool is called via MCP.
  Module 6: We added evals in this module to test scenarios.
2. Module 2: While answering , the AI cites the rule it is refering to which can be check there itself. It is also safe guarded against made up ids 
  Module 6: To test for correctness we use evals and scenarios. The ideal answers are given to verified against. We also use recordings.

3. Module 3a: The agent does not take the ID from the chat and use it as the user's id for permissions.
  Module 3b : The agent is not allowed to make more than API calls after 4 failures. We do this by adding the condition in the condition node which redirects to output incase the max limit is reached. It also does not allow the user to see the claims of another user . 
  Module 4: It is not allowed to make duplicate entries of receipts and does not read anything other than the bill items. 
  This is enforced via Guardrails and duplicate checking mechanism.
  Module 5:The agent is not allowed to approve any calims of the employers beyond the limits . A claim request is sent to the Manager which then decides whether to approve or reject. This is done by setting limits.

4. Module 1 ans: Module 1 ans: Three tries with a growing wait. Then an apology
5. Module 1 ans: Only user prompts goes to the models while the keys safely remain in .env file
   Module 3a: Only tools and tool description goes to the MCP

6.Module 2: It uses cosine similiarity to find rules close to the question rather than exact wording. It depends on meanings using embeddings. 
Module 3b: We use TypedDict in LangGraph to take input of States and maintain the context info.
Module 4: A pattern match algorithm along with a decision table is used for duplicate checking.
Module 5: A state machine is used to build the claim's life with waiting, approval or rejection. Hashing is used to prevent the alteration of links

7. Module 1 ans: The answer costs from 60 tokens to 80 tokens , depending on the questions and normally takes about 0.5 to 1.5 seconds and upto 3s in case of API call failure.
Module 3a : There is mo specific limit, it depends on number of tools called.
Module 4: One answer costs more than 1000 tokens upto 1.7s 
Module 6:The answers cost approx 8 seconds for question answering, with a range of 4-17 seconds. I takes about 7200 tokens combined for 5 answers

8. Module 1 : I established connection between the interface and the gemini model via api . Made the chatbot functional and added fallback mechanism in case of connection timeout. 
Module 2: I used RAG to empower the Chatbot with a handbook of company policies allowing the bot to answer with accurate information
Module 3a: We built MCP server to facilitate our agent to use tools.
Module 3b: We implemented a workflow using LangGraph keeping track of states, no of steps, token consumtion and using decision node to decide whether to conitnue or not with the calls , based on the number of calls done. 
Module 4: We implemented a OCR and a duplicate checking algorithm to take input as images and make cliams , while checking for duplicates.
Module 5: We used HMAC to sign and validae approved links and record manager decisions with first click wins logic .
Module 6: we added evals with scenarios for comprehensive scenario based testing of the AI model