# HNG Internship Stage 1 - String Analyzer Service

This is my submission for the **HNG Internship Stage 1 Task** where I built a **RESTful API** using **Python and Flask** that analyzes strings and stores their computed properties.

---

## 🧠 Features

For each analyzed string, the service computes and stores the following properties:

- `length`: Number of characters in the string
- `is_palindrome`: Boolean indicating if the string reads the same forwards and backwards (case-insensitive)
- `unique_characters`: Count of distinct characters in the string
- `word_count`: Number of words separated by whitespaces
- `sha256_hash`: SHA-256 hash of the string for unique identification
- `character_frequency_map`: Dictionary mapping each character to its occurrence count
- `created_at`: Timestamp of when the string was analyzed

The service supports the following endpoints:

1. **Create / Analyze String**: `POST /strings`
2. **Get Specific String**: `GET /strings/{string_value}`
3. **Get All Strings with Filtering**: `GET /strings`
4. **Natural Language Filtering**: `GET /strings/filter-by-natural-language?query=<query>`
5. **Delete String**: `DELETE /strings/{string_value}`

---

## 💻 Dependencies

- Python 3.8+
- Flask
- hashlib (built-in Python module)
- json (built-in Python module)
- datetime (built-in Python module)
- os (built-in Python module)

## Set Up Instructions

### Create a virtual environment

```bash
python3 -m venv venv

source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run the Application

```bash
python3 routes.py

```
