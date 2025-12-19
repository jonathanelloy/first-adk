# Simple Google ADK Project
Simple AI Agent to answer simple stocks questions with integration with Financial Modeling Prep API

### Requirements:
1. Install uv
2. Install Python3.10 (or any python version 3)
3. Google API token
4. Financial Modeling Prep API Key

### Steps:
1. uv venv
2a. For linux source .venv/bin/activate
2b. For windows .venv\Scripts\activate
3. uv sync
4. ./start.sh

### Sample Interactions
Interaction 1
![Interaction 1](assets/sample_question_1.png)

Interaction 2 and 3
![Interaction 2 and 3](assets/sample_questions_2_and_3.png) 

### Design
1. For prompting I generate it from AI itself from the given functionalities/tools that I provided.
Make sure that the AI understand that it has all the tools necessary to respond to user.
2a. For compound tools, Price and Peers can be called together and top 3 Profiles Peers will wait for Peers task.
After Peers task done, I created 3 tasks for fetching 3 profiles altogeher before return it to upstream.
2b. For initial Price and Peers, I created two tasks and create a gather pool. Only then gather pool done, I created
3 tasks for top 3 peers, and create another gather pool. Once all of them returned, compile it in one dictionary.

### AI Tool Usages
Free-Tier chatGPT created asyncio implementations, and also the setup shell script. Based on the asyncio docs, 
I created a simple API call then I put those functions to chatGPT and prompt it so that it understands the API
call flows. It returned as I expected. Since I seldom use asyncio library, I need to make this development quicker
with chatGPT.

### Improvements
This work assume that user will ask the popular stock on the Financial Modeling Prep (ie. GOOGL, AAPL) hence 
no big out-of-context handling prompt for the AI (and also due to tight rate limit from Google). That's why
for development, it's focusing on the API or agent tools development, compare to prompting the agent.
First thing first if I got another day, I will improve the Agent handling towards user inputs (ie. improve the agent prompt)
so that it can have better conversation with the users.
