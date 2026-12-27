# Aurex AI

A small AI chatbot that runs in the browser. Powered by Ayush (college project).

## Technology
- Python and Flask (server)
- HTML, CSS and JavaScript (chat page)
- Google Gemini API (AI answers)

## How to run
1. Copy `.env.example` to `.env` and paste your Gemini API key after `GEMINI_API_KEY=`
2. Double-click `run.bat`
3. If the page opens before the server is ready, refresh it

Or run it by hand: `pip install -r requirements.txt`, then `python app.py`,
then open http://127.0.0.1:5000

## How to host on Vercel
1. On Vercel, choose **Add New > Project** and import this repository
2. Add an environment variable named `GEMINI_API_KEY` with your key
3. Press **Deploy**

## How it works
1. The user types a message on the web page.
2. JavaScript sends the conversation to the Flask server.
3. Flask sends it to the Gemini AI model with the secret API key.
4. The answer comes back and is shown as a chat bubble.
5. If Gemini cannot be reached, the server uses its built-in basic answers.
