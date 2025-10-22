from utils import get_char_frequency, get_length, get_unique_characters, get_word_count, is_palindrome, hash_string
from flask import Flask, request, jsonify
import json, os
from datetime import datetime

path = "storage.json"
app = Flask(__name__)

@app.route("/strings", methods=['POST'])
def create_string_info():
    data = request.get_json()
    
    # Validate request body
    if not data or "value" not in data:
        return jsonify({"error": "The request is invalid"}), 400

    value = data["value"]
    if not isinstance(value, str):
        return jsonify({"error": "Invalid data type for 'value' (must be string)"}), 422

    # Prepare analyzed string object
    store = {
        "id": hash_string(value),
        "value": value,
        "properties": {
            "length": get_length(value),
            "is_palindrome": is_palindrome(value),
            "unique_characters": get_unique_characters(value),
            "word_count": get_word_count(value),
            "sha256_hash": hash_string(value),
            "character_frequency_map": get_char_frequency(value)
        },
        "created_at": datetime.now().isoformat()
    }

    # Load existing strings or initialize empty list
    if os.path.exists(path):
        with open(path, "r+", encoding="utf-8") as f:
            try:
                existing_data = json.load(f)
            except json.JSONDecodeError:
                existing_data = []

            # Check for duplicates
            for item in existing_data:
                if item["value"] == value:
                    return jsonify({"error": "String already exists"}), 409

            # Append new string and save
            existing_data.append(store)
            f.seek(0)
            f.truncate()
            json.dump(existing_data, f, indent=2)
    else:
        # File doesn't exist, create and save new list
        with open(path, "w", encoding="utf-8") as f:
            json.dump([store], f, indent=2)

    # Return only the new analyzed string
    return jsonify(store), 201

@app.route("/strings/<string:string_value>", methods=["GET"])
def get_string(string_value):
    if not os.path.exists(path):
        return jsonify({"error": "String does not exist in the system"}), 404

    with open(path, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            data = []

    for item in data:
        if item["value"] == string_value:
            return jsonify(item), 200

    return jsonify({"error": "String does not exist in the system"}), 404

@app.route("/strings", methods=["GET"])
def get_all_strings():
    if not os.path.exists(path):
        return jsonify({"data": [], "count": 0, "filters_applied": {}}), 200

    with open(path, "r", encoding="utf-8") as f:
        try:
            all_strings = json.load(f)
        except json.JSONDecodeError:
            all_strings = []

    # Read query parameters
    query_params = {
        "is_palindrome": request.args.get("is_palindrome"),
        "min_length": request.args.get("min_length"),
        "max_length": request.args.get("max_length"),
        "word_count": request.args.get("word_count"),
        "contains_character": request.args.get("contains_character")
    }

    # Prepare filters_applied dict for the response
    filters_applied = {}

    # Apply filtering
    filtered = all_strings
    try:
        if query_params["is_palindrome"] is not None:
            val = query_params["is_palindrome"].lower()
            if val not in ("true", "false"):
                raise ValueError
            bool_val = val == "true"
            filtered = [s for s in filtered if s["properties"]["is_palindrome"] == bool_val]
            filters_applied["is_palindrome"] = bool_val

        if query_params["min_length"] is not None:
            min_len = int(query_params["min_length"])
            filtered = [s for s in filtered if s["properties"]["length"] >= min_len]
            filters_applied["min_length"] = min_len

        if query_params["max_length"] is not None:
            max_len = int(query_params["max_length"])
            filtered = [s for s in filtered if s["properties"]["length"] <= max_len]
            filters_applied["max_length"] = max_len

        if query_params["word_count"] is not None:
            wc = int(query_params["word_count"])
            filtered = [s for s in filtered if s["properties"]["word_count"] == wc]
            filters_applied["word_count"] = wc

        if query_params["contains_character"] is not None:
            char = query_params["contains_character"]
            if len(char) != 1:
                raise ValueError
            filtered = [s for s in filtered if char in s["value"]]
            filters_applied["contains_character"] = char

    except ValueError:
        return jsonify({"error": "Invalid query parameter values or types"}), 400

    return jsonify({
        "data": filtered,
        "count": len(filtered),
        "filters_applied": filters_applied
    }), 200

@app.route("/strings/filter-by-natural-language", methods=["GET"])
def natural_language_filter():
    query = request.args.get("query")
    if not query:
        return jsonify({"error": "Query parameter is required"}), 400

    # Example simple parser function for demonstration
    def parse_query(query: str):
        query = query.lower()
        filters = {}

        if "single word" in query:
            filters["word_count"] = 1
        if "palindromic" in query or "palindrome" in query:
            filters["is_palindrome"] = True
        if "longer than" in query:
            try:
                length = int(query.split("longer than")[1].split()[0])
                filters["min_length"] = length + 1
            except:
                return None
        if "containing the letter" in query:
            try:
                char = query.split("containing the letter")[1].strip()[0]
                filters["contains_character"] = char
            except:
                return None

        return filters if filters else None

    parsed_filters = parse_query(query)

    if not parsed_filters:
        return jsonify({"error": "Unable to parse natural language query"}), 400

    # Load existing strings
    if not os.path.exists(path):
        return jsonify({"error": "No strings stored yet"}), 404

    with open(path, "r", encoding="utf-8") as f:
        strings = json.load(f)

    # Apply parsed filters
    filtered = []
    for item in strings:
        props = item["properties"]
        match = True
        for key, val in parsed_filters.items():
            if key == "contains_character" and val not in item["value"]:
                match = False
            elif key in props and props[key] != val:
                match = False
            elif key == "min_length" and props["length"] < val:
                match = False
        if match:
            filtered.append(item)

    # If filters are conflicting (e.g., impossible combination)
    if parsed_filters.get("word_count") and parsed_filters.get("min_length") and parsed_filters["min_length"] > 1000:
        return jsonify({"error": "Conflicting filters"}), 422

    return jsonify({
        "data": filtered,
        "count": len(filtered),
        "interpreted_query": {
            "original": query,
            "parsed_filters": parsed_filters
        }
    }), 200

@app.route("/strings/<string_value>", methods=["DELETE"])
def delete_string(string_value):
    if not os.path.exists(path):
        return jsonify({"error": "String does not exist"}), 404

    with open(path, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            return jsonify({"error": "Storage file is corrupted"}), 500

    updated_data = [item for item in data if item["value"] != string_value]

    if len(updated_data) == len(data):
        # No string was removed → string not found
        return jsonify({"error": "String does not exist"}), 404

    # Write back the updated list
    with open(path, "w", encoding="utf-8") as f:
        json.dump(updated_data, f, indent=2)

    return "", 204  # Success with no content



if __name__ == "__main__":
    app.run(debug=False)

