# DailyEnlishQuestion

A Python application that generates daily English vocabulary questions using AI. The app randomly selects a word from a CSV file and uses OpenAI's LLM to create a fill-in-the-blank sentence with multiple-choice options and explanations.

## Features

- Randomly picks a word from a CSV file
- Uses OpenAI's LLM to generate:
  - A sentence with a blank space for the selected word
  - Multiple-choice options (A, B, C, D)
  - An English explanation of the sentence
- Exits automatically after generating the question

## Requirements

- Python 3.7+
- OpenAI API key
- CSV file containing vocabulary words

## Setup

1. **Create a virtual environment (venv):**

   ```bash
   python3 -m venv venv
   ```

2. **Activate the virtual environment:**

   - On Linux/Mac:

     ```bash
     source venv/bin/activate
     ```

   - On Windows:

     ```bash
     venv\Scripts\activate
     ```

3. **Install dependencies:**

   ```bash
   pip install openai pandas
   ```

4. **Set up your OpenAI API key:**

   - Create a `.env` file or set environment variable:

     ```bash
     export OPENAI_API_KEY="your-api-key-here"
     ```

5. **Prepare your CSV file:**
   - The app uses `mywords.csv` by default
   - The CSV should have at least one column containing words

## Usage

### Running Locally

Run the application:

```bash
python app.py
```

The app will:

1. Load words from the CSV file
2. Randomly select one word
3. Call OpenAI API to generate a question with:
   - A sentence with a blank
   - Four multiple-choice options (A, B, C, D)
   - An explanation in English
4. Display the question and exit

### Running with Docker

1. **Build the Docker image:**

   ```bash
   docker build -t daily-english-question .
   ```

2. **Run the container:**

   ```bash
   docker run -e OPENAI_API_KEY="your-api-key-here" daily-english-question
   ```

   Or if you have the API key in an environment variable:

   ```bash
   docker run -e OPENAI_API_KEY="${OPENAI_API_KEY}" daily-english-question
   ```

## Project Structure

```text
DailyEnlishQuestion/
├── README.md
├── app.py
├── mywords.csv
├── requirements.txt
├── Dockerfile
├── .dockerignore
└── venv/
```

## Notes

- Make sure your CSV file is properly formatted
- Ensure you have sufficient OpenAI API credits
- The app exits automatically after generating one question
