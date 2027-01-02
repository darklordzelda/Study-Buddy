# Study Buddy

A revision helper that answers questions from uploaded lecture PDFs, shows the page and quote behind each answer, and saves questions to a mistake bank for later review.

I built it because general chatbots sometimes answer outside my course's scope if without specific guidelines sent with prompt, even if the scope is specified it could still be lost in long context. Furthermore, it is hard to keep track of mistakes after each study session. Study Buddy sends the model only the lectures I choose, asks it to stay within them without requiring user to mention it every time, and shows a quote and page label I can check. I can then save any question to a local mistake bank with one click.

![Study-Buddy web interface](screenshot-1.png)

![Asking a question and getting a sourced answer](screenshot-2.png)

![Mistake Bank](screenshot-3.png)

## What it does

- **Answers from your lectures:** upload PDFs, choose one or more, and ask a question.
- **Shows the source:** each answer comes with a quote, the file name and the page number.
- **Says when it isn't covered:** the model is told to reply "Not in the uploaded material" instead of guessing.
- **Keeps a mistake bank:** save a question, its answer and your own note to a Markdown file you can open any time.

## How it works

1. Uploaded PDFs are saved to a local `materials` folder, so you only upload them once.
2. PyMuPDF extracts the text page by page. Each page gets a label such as `[lecture.pdf, page 7]`, which lets the model cite it.
3. The labelled text and the question are sent to a language model, which is asked to reply in JSON.
4. The app checks that the reply has every field it needs, then displays it. If the format is wrong, it shows the raw reply.

## Built with

Python, Streamlit, PyMuPDF, and the OpenAI Python library connected to SoCLaaS, the NUS School of Computing's model service.

## Run it yourself

You need Python 3.10 or later and an API key for SoCLaaS.
To use another OpenAI-compatible service, change `base_url` and `MODEL` in `app.py`.

1. Install the libraries:

   ```bash
   python -m pip install -r requirements.txt
   ```

2. Create a file called `.streamlit/secrets.toml` with your key:

   ```toml
   SOCLAAS_API_KEY = "your-key-here"
   ```

3. Start the app:

   ```bash
   python -m streamlit run app.py
   ```

Lecture files and API keys are not included in this repository.

## Current limits

- Every page of the chosen lectures is sent with each question, so choosing many lectures makes answers slower.
- Only text is read. Diagrams and scanned pages are not.
- The model can still make mistakes, so check the cited page.

## Next steps

- [ ] Search all lectures and send only the most relevant pages, measured on a set of test questions
- [ ] Generate new practice questions from the mistake bank
- [ ] Show a preview of the cited page next to the answer
- [ ] Send handwritten workings from another device to the app for feedback

## About this project

This is my first self-started project. I built it largely with help from Claude working through the code so that to ensure I do have understanding on my code and is able to keep improving it.
