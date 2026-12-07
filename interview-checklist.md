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

1.Module 3a- I have created a tool that limits the other employess from seeing others info. In this just the tool is made .It cannot be stop in loop forever. it uses mcp.
Module 3b- In this we start and then we give the model the prompt and then id it has vaild things then it goes to tool it uses that and then goes back to the model. and there is a loop. 
Module 6- I have added testes in this to see if the system is working correctly or not . The system runs this test using previously saved gemini responses.
2.It searches for what has been seaeched and then it compare it with cosine rule and give me the id with the closest ans(top k ans are given).
module 6- Evaluation runner checks if the actual response matches the senario or not . We also check for task sucess , halucinations etc

3.Module 3a-The agent doen't not give the info of someone to the other person . It is enforced by using 0 input parameter.
Module 3b- The agent is not allowed to do more than 4 agent call. also it can't see others info. 
Module 4- It does not allowed to make decisions on its own. It will read the rules and then from there it can decide . 
Module 5- Agent should not forge accept and reject We use Hmac-sha 256 for this. 
4.If that happens then it waits for an some time and then . It does that 3 time with exponentially growing time. If still it fails then an error msg is shown. 
5.The data like employess id etc goes in . 
6.Module 1- It retireves and from api key . If server is busy then it waits for exponential time and 3 times and if still fails then returns a sorry msg.
Module 3b-It replies on model step function, also it uses trees (langchain).
Module 2 - It uses a handbook and then sends ans from it. It uses vector method to check for the nearest value and then return the and ( top 5 values).
Module 5- We use HMAC-SHA 256 to quthnticate the token. 
Module 4- We have used normailazation vector . 
7.Module 1- The tokens and seconds in the replies. 
  Module 2- We break the data into chunks and then accodring to that we find the cost using langsmith
  Module 3a- Reading and iterating the csv . 
  module 3b- no of calls
  Module 4- every look up 
  Module 6- Tokens used by ai and how fast it responds.
8.Module 3a- I have built a tool that will not allow any other person to see others info . Also MCP is used. In this jujst tool is made . 
Module 3b- Here we are calling the tools. The model checks if it has proper parameters . If it has then it goes to the tool perform the function and then give the ans to model .
Module 4- I have build decide a claim in code. We have 3 rules and it evlaute things based on that and evaluate them accordingly 
Module 5- I have build an agent in which the request goes to the manager for approval so in that we use digital signature to authenticate .
Module 6- I have added 2 evlautions senarios . 1st verifies autiomatic approval and 2nd verifies that does not contain something fishy. 

