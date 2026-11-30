# AI Product Owner Assistant

A multi-agent app that turns a business requirement into user stories, acceptance criteria, a prioritised backlog, a PRD and a clickable prototype. Built for an online yoga and wellness app.

## Workflow

1. **Requirement Analysis Agent**: personas, functional requirements, assumptions, open questions
2. **User Story Agent**: user stories with Given / when / then acceptance criteria
3. **Human review**: the Product Owner approves or requests changes
4. **Backlog Agent**: epics, MoSCoW priority, MVP scope
5. **PRD Agent**: full PRD, exportable as Word, PDF or Markdown
6. **Prototype Agent**: builds a clickable HTML prototype from the PRD
7. **Review Agent**: checks the prototype against the PRD and lists fixes

## Tech stack

LangChain, LangGraph, Google Gemini API, Streamlit, Python 3.11

## Setup

1. Clone the repo and create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```
2. Install packages: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and add your Gemini API key from https://aistudio.google.com/apikey
4. Run: `streamlit run app.py`

## Usage

Paste a business requirement into the text box, review the generated stories, approve, then download the PRD or create a prototype.
A sample generated PRD and prototype are in the `samples/` folder. Download `prototype.html` and open it in a browser.

## Notes

- AI output needs human review before use.
- Subscription prices and other sample data in the prototype are placeholders.