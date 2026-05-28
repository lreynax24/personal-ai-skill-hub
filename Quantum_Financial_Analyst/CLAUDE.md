Please build a localized, lightweight "Quantum Computing Sector Intelligence Agent" in this directory. Follow this specific architectural design:

1. Setup & Environment:
- Create a clean directory structure with a dedicated python virtual environment.
- Core dependencies should include: requests, praw (for legal Reddit API interaction), and nltk (for VADER sentiment analysis).

2. Core Data Engines:
- Download files from EDGAR, can we do that? What other sources could we use?
- Stocktwits Stream: Query the public endpoint `https://api.stocktwits.com/api/2/streams/symbol/{ticker}.json` for tickers like INFQ and HQ. Extract the total volume of messages in the payload, the ratio of Bullish vs. Bearish user-tagged flairs, and a string array of the 5 most recent messages.
- Reddit PRAW Stream: Set up a structured, secure configuration block checking for REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET environment variables. If present, use PRAW to search all of Reddit for the keywords "Infleqtion" and "Horizon Quantum", sorting by "new".

3. The Structural Noise Filter:
- Rather than just dumping raw text, write a parsing function that calculates a "Crowd Hype Velocity Score" based on message frequency trends.
- Use NLTK's SentimentIntensityAnalyzer to output a clean Positive/Negative polarization baseline.

4. Output Delivery:
- We probably want a user interface (I mean use localhost:...) to show the summaries and perhaps some statistics. The goal is to minimize the time I spend looking up quantum news or visiting more than one website. Also, the system must be built as a Routine to have it do something every week.
- I want the agent to be up to date on new quantum news released by public and private quantum companies. I want summaries and if the company has not released news lately then the agent must say so. Thus, we probably want to keep a log to store the dates of the last set of news that were read by the agent.
- I want links to the references in case I want to explore further.
- Ensure it handles all low-volume bid/ask spread or illiquidity edge cases safely without crashing.

Please before implementing ask questions and once I approve, initialize the project directory, install the required packages, and write the complete, clean python code. Test the script execution once complete and confirm the output payload matches our structural data parameters.