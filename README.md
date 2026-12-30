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
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**

   The application requires the following environment variables:

   **Required:**
   - `OPENAI_KEY`: Your OpenAI API key (or compatible API key)
   - `TELEGRAM_RELAY_DOMAIN`: Base URL of the Telegram relay service (for example, `https://notify.example.com`)
   - `TELEGRAM_BOT_TOKEN`: Your Telegram bot token
   - `TELEGRAM_CHAT_ID`: Your Telegram chat ID where messages will be sent

   **Optional:**
   - `OPENAI_BASE_URL`: Custom OpenAI API base URL (defaults to official OpenAI API if not set)
     - Example: `https://api.gptsapi.net` for custom API endpoints

   **Setting environment variables:**

   You can set them in several ways:

   **Option 1: Export in your shell (`.zshrc`, `.bashrc`, etc.):**

   ```bash
   export OPENAI_KEY="sk-your-api-key-here"
   export OPENAI_BASE_URL="https://api.gptsapi.net"
   export TELEGRAM_RELAY_DOMAIN="https://notify.example.com"
   export TELEGRAM_BOT_TOKEN="your-telegram-bot-token"
   export TELEGRAM_CHAT_ID="your-telegram-chat-id"
   ```

   Then source your shell config:
   ```bash
   source ~/.zshrc  # or source ~/.bashrc
   ```

   **Option 2: Set them inline when running:**

   ```bash
   OPENAI_KEY="sk-..." OPENAI_BASE_URL="https://api.gptsapi.net" \
   TELEGRAM_RELAY_DOMAIN="https://notify.example.com" \
   TELEGRAM_BOT_TOKEN="..." TELEGRAM_CHAT_ID="..." python app.py
   ```

   **Note:** The app can automatically read variables from `~/.zshrc` if they're not set in the environment.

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
   - A Chinese explanation of the sentence
4. Send the question and options to Telegram immediately
5. Wait 60 seconds
6. Send the answer and explanation to Telegram
7. Display the question and exit

### Running with Docker

1. **Build the Docker image:**

   ```bash
   docker build -t daily-english-question .
   ```

2. **Run the container with environment variables:**

   ```bash
   docker run \
     -e OPENAI_KEY="your-api-key-here" \
     -e OPENAI_BASE_URL="https://api.gptsapi.net" \
     -e TELEGRAM_RELAY_DOMAIN="https://notify.example.com" \
     -e TELEGRAM_BOT_TOKEN="your-telegram-bot-token" \
     -e TELEGRAM_CHAT_ID="your-telegram-chat-id" \
     daily-english-question
   ```

   Or if you have the variables already set in your environment:

   ```bash
   docker run \
     -e OPENAI_KEY="${OPENAI_KEY}" \
     -e OPENAI_BASE_URL="${OPENAI_BASE_URL}" \
     -e TELEGRAM_RELAY_DOMAIN="${TELEGRAM_RELAY_DOMAIN}" \
     -e TELEGRAM_BOT_TOKEN="${TELEGRAM_BOT_TOKEN}" \
     -e TELEGRAM_CHAT_ID="${TELEGRAM_CHAT_ID}" \
     daily-english-question
   ```

   **Note:** `OPENAI_BASE_URL` is optional. If not provided, the app will use the default OpenAI API endpoint.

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

## Environment Variables Reference

| Variable | Required | Description | Example |
|----------|----------|-------------|---------|
| `OPENAI_KEY` | Yes | Your OpenAI API key or compatible API key | `sk-...` |
| `OPENAI_BASE_URL` | No | Custom API base URL (for non-OpenAI endpoints) | `https://api.gptsapi.net` |
| `TELEGRAM_RELAY_DOMAIN` | Yes | Base URL of the Telegram relay service; appends `/bruce/notify/tg/send` | `https://notify.example.com` |
| `TELEGRAM_BOT_TOKEN` | Yes | Telegram bot token from @BotFather | `123456:ABC-DEF...` |
| `TELEGRAM_CHAT_ID` | Yes | Telegram chat ID where messages will be sent | `123456789` |

### Getting Telegram Credentials

1. **Create a Telegram Bot:**
   - Message [@BotFather](https://t.me/botfather) on Telegram
   - Use `/newbot` command and follow instructions
   - Save the bot token you receive

2. **Get your Chat ID:**
   - Start a chat with your bot
   - Send a message to your bot
   - Visit: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
   - Look for `"chat":{"id":123456789}` in the response
   - The number is your chat ID

## Notes

- Make sure your CSV file is properly formatted
- Ensure you have sufficient OpenAI API credits
- The app exits automatically after generating one question
- The app reads environment variables from `~/.zshrc` if not set in the environment
- Explanations are provided in Chinese
