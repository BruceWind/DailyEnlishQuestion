#!/usr/bin/env python3
"""
Daily English Question Generator
Randomly selects a word from CSV and generates a fill-in-the-blank question using OpenAI.
"""

import os
import random
import csv
import sys
import re
import time
import requests
from openai import OpenAI


def load_words_from_csv(csv_file='mywords.csv'):
    """
    Load words from CSV file.
    Expected format: #,单词,音标,解释,笔记
    Returns a list of words (from the second column).
    """
    words = []
    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            # Skip header
            next(reader, None)
            
            for row in reader:
                # Skip empty rows
                if not row or len(row) < 2:
                    continue
                
                # Get the word from the second column (index 1)
                word = row[1].strip()
                if word:  # Only add non-empty words
                    words.append(word)
        
        if not words:
            print(f"Error: No words found in {csv_file}")
            sys.exit(1)
            
        return words
    except FileNotFoundError:
        print(f"Error: CSV file '{csv_file}' not found.")
        sys.exit(1)
    except Exception as e:
        print(f"Error reading CSV file: {e}")
        sys.exit(1)


def get_random_word(words):
    """Randomly select a word from the list."""
    return random.choice(words)


def generate_question(word, api_key, base_url=None, model='gpt-6-luna', correct_option='A'):
    """
    Call OpenAI API to generate a fill-in-the-blank question.
    Returns a formatted question with options and explanation.
    """
    # Configure OpenAI client with custom base URL if provided
    if base_url:
        client = OpenAI(api_key=api_key, base_url=base_url)
    else:
        client = OpenAI(api_key=api_key)
    
    prompt = f"""Generate an English vocabulary question for the word: "{word}"

Requirements:
1. Create a sentence with a blank space (use _____ to represent the blank) where the word "{word}" should be placed
2. Provide 4 multiple-choice options labeled A, B, C, D
3. The correct answer must be "{word}", placed at option {correct_option}
4. The other 3 options should be plausible but incorrect alternatives
5. Provide a Chinese explanation of the sentence and why the correct answer is "{word}"

Format your response as:
SENTENCE: [sentence with blank]
A) [option]
B) [option]
C) [option]
D) [option]
EXPLANATION: [explanation in Chinese]
"""
    
    last_error = None
    for attempt in range(3):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You are an English language teacher creating vocabulary exercises. Provide explanations in Chinese."},
                    {"role": "user", "content": prompt}
                ]
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            last_error = e
            status = getattr(e, 'status_code', None)
            transient = status is None or status in (404, 429) or status >= 500
            if not transient or attempt == 2:
                break
            print(f"API error (attempt {attempt + 1}/3): {e}; retrying...")
            time.sleep(5)
    
    print(f"Error calling OpenAI API: {last_error}")
    sys.exit(1)


def parse_question_response(response_text, word=''):
    """
    Parse the AI response to extract sentence, options, answer, and explanation.
    Returns a dictionary with parsed components.
    """
    result = {
        'sentence': '',
        'options': {},
        'answer': '',
        'explanation': ''
    }
    
    # Extract sentence
    sentence_match = re.search(r'SENTENCE:\s*(.+?)(?=\n[A-Z]|$)', response_text, re.IGNORECASE | re.DOTALL)
    if sentence_match:
        result['sentence'] = sentence_match.group(1).strip()
    
    # Extract options A, B, C, D
    for option in ['A', 'B', 'C', 'D']:
        option_pattern = rf'{option}\)\s*(.+?)(?=\n[A-Z]\)|EXPLANATION:|$)'
        option_match = re.search(option_pattern, response_text, re.IGNORECASE | re.DOTALL)
        if option_match:
            result['options'][option] = option_match.group(1).strip()
    
    # Find the letter whose option matches the correct word
    correct_letter = 'A'
    for letter, text in result['options'].items():
        if word and word.strip().lower() in text.strip().lower():
            correct_letter = letter
            break
    correct_text = result['options'].get(correct_letter, '')
    result['answer_letter'] = correct_letter
    result['answer'] = f"{correct_letter}) {correct_text}" if correct_text else ''
    
    # Extract explanation
    explanation_match = re.search(r'EXPLANATION:\s*(.+?)$', response_text, re.IGNORECASE | re.DOTALL)
    if explanation_match:
        result['explanation'] = explanation_match.group(1).strip()
    
    return result


def escape_html(text):
    """
    Escape HTML special characters to prevent parsing errors.
    """
    if not text:
        return ''
    return (str(text)
            .replace('&', '&amp;')
            .replace('<', '&lt;')
            .replace('>', '&gt;')
            .replace('"', '&quot;')
            .replace("'", '&#39;'))


def send_telegram_message(domain, bot_token, chat_id, message, parse_mode='HTML'):
    """
    Send a message to Telegram.
    Returns True if successful, False otherwise.
    """
    url = f"{domain.rstrip('/')}/bruce/notify/tg/send"
    payload = {
        'token': bot_token,
        'chat_id': chat_id,
        'text': message,
        'parse_mode': parse_mode
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        return True
    except requests.exceptions.RequestException as e:
        print(f"Error sending message to Telegram: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Response: {e.response.text}")
        return False


def send_question_to_telegram(domain, bot_token, chat_id, word, parsed_data):
    """
    Send the question and options to Telegram immediately.
    """
    # Escape HTML special characters
    word_escaped = escape_html(word)
    sentence_escaped = escape_html(parsed_data['sentence'])
    option_a = escape_html(parsed_data['options'].get('A', 'N/A'))
    option_b = escape_html(parsed_data['options'].get('B', 'N/A'))
    option_c = escape_html(parsed_data['options'].get('C', 'N/A'))
    option_d = escape_html(parsed_data['options'].get('D', 'N/A'))
    
    message = f"""📚 <b>Daily English Question</b>

<b>Question:</b>
{sentence_escaped}

<b>Options:</b>
A) {option_a}
B) {option_b}
C) {option_c}
D) {option_d}
"""
    
    if send_telegram_message(domain, bot_token, chat_id, message):
        print("Question and options sent to Telegram successfully!")
        return True
    return False


def send_answer_to_telegram(domain, bot_token, chat_id, word, parsed_data):
    """
    Send the answer and explanation to Telegram.
    """
    # Escape HTML special characters
    word_escaped = escape_html(word)
    answer_escaped = escape_html(parsed_data['answer'])
    explanation_escaped = escape_html(parsed_data['explanation'])
    
    message = f"""✅ <b>Answer & Explanation</b>

<b>Word:</b> {word_escaped}

<b>Correct Answer:</b> {answer_escaped}

<b>Explanation:</b>
{explanation_escaped}
"""
    
    if send_telegram_message(domain, bot_token, chat_id, message):
        print("Answer and explanation sent to Telegram successfully!")
        return True
    return False


def load_env_from_zshrc(zshrc_path=None):
    """
    Load environment variables from .zshrc file.
    Returns a dictionary of environment variables.
    """
    if zshrc_path is None:
        zshrc_path = os.path.expanduser('~/.zshrc')
    
    env_vars = {}
    
    if not os.path.exists(zshrc_path):
        return env_vars
    
    try:
        with open(zshrc_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                # Skip comments and empty lines
                if not line or line.startswith('#'):
                    continue
                
                # Match lines like: VARIABLE_NAME="value" or VARIABLE_NAME='value'
                # Also handle: export VARIABLE_NAME="value"
                # Pattern: (export\s+)?VAR_NAME=["']value["']
                match = re.match(r'^(export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*["\']([^"\']*)["\']\s*$', line)
                if match:
                    var_name = match.group(2)
                    var_value = match.group(3)
                    env_vars[var_name] = var_value
                else:
                    # Try without quotes: VARIABLE_NAME=value
                    match = re.match(r'^(export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.+?)\s*$', line)
                    if match:
                        var_name = match.group(2)
                        var_value = match.group(3).strip()
                        # Remove quotes if present
                        var_value = var_value.strip('"\'')
                        env_vars[var_name] = var_value
    except Exception as e:
        print(f"Warning: Could not read {zshrc_path}: {e}")
    
    return env_vars


def get_env_var(var_name, zshrc_vars=None):
    """
    Get environment variable, first from os.environ, then from .zshrc if available.
    """
    # First try environment variables
    value = os.getenv(var_name)
    if value:
        return value
    
    # If not found, try reading from .zshrc
    if zshrc_vars is None:
        zshrc_vars = load_env_from_zshrc()
    
    return zshrc_vars.get(var_name)


def main():
    """Main function to run the application."""
    # Load variables from .zshrc as fallback
    zshrc_vars = load_env_from_zshrc()
    
    # Get environment variables (from env or .zshrc)
    api_key = get_env_var('OPENAI_KEY', zshrc_vars)
    base_url = get_env_var('OPENAI_BASE_URL', zshrc_vars)
    model = get_env_var('OPENAI_MODEL', zshrc_vars) or 'gpt-6-luna'
    telegram_bot_token = get_env_var('TELEGRAM_BOT_TOKEN', zshrc_vars)
    telegram_chat_id = get_env_var('TELEGRAM_CHAT_ID', zshrc_vars)
    domain = get_env_var('TELEGRAM_RELAY_DOMAIN', zshrc_vars)

    print(f"Base URL: {base_url}")
    print(f"Model: {model}")

    if not api_key:
        print("Error: OPENAI_KEY environment variable not set.")
        print("Please set it using: export OPENAI_KEY='your-api-key'")
        sys.exit(1)
    
    if not domain or not telegram_bot_token or not telegram_chat_id:
        print("Warning: TELEGRAM_RELAY_DOMAIN, TELEGRAM_BOT_TOKEN, or TELEGRAM_CHAT_ID not set.")
        print("Question will be displayed but not sent to Telegram.")
    
    # Load words from CSV
    print("Loading words from CSV...")
    words = load_words_from_csv('mywords.csv')
    print(f"Loaded {len(words)} words.\n")
    
    # Randomly select a word
    selected_word = get_random_word(words)
    print(f"Selected word: {selected_word}\n")
    
    # Generate question using OpenAI
    print("Generating question with OpenAI...\n")
    correct_option = random.choice(['A', 'B', 'C', 'D'])
    question_response = generate_question(selected_word, api_key, base_url, model, correct_option)
    
    # Parse the response
    parsed_data = parse_question_response(question_response, selected_word)
    
    # Display the question
    print("=" * 60)
    print("DAILY ENGLISH QUESTION")
    print("=" * 60)
    print(question_response)
    print("=" * 60)
    
    # Send to Telegram if credentials are available
    if domain and telegram_bot_token and telegram_chat_id:
        print("\nSending question and options to Telegram...")
        send_question_to_telegram(domain, telegram_bot_token, telegram_chat_id, selected_word, parsed_data)
        
        # Wait 60 seconds before sending the answer
        print("\nWaiting 60 seconds before revealing the answer...")
        time.sleep(60)
        
        print("\nSending answer and explanation to Telegram...")
        send_answer_to_telegram(domain, telegram_bot_token, telegram_chat_id, selected_word, parsed_data)
    else:
        print("\nSkipping Telegram notification (credentials not set).")
    
    # Exit
    print("\nQuestion generated successfully. Exiting...")


if __name__ == "__main__":
    main()
