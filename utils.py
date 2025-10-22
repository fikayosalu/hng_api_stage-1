import hashlib

def get_length(str: str)-> int:
  return len(str)

def get_unique_characters(value: str)-> int:
  unique = set(value)
  return len(unique)

def get_word_count(value: str)-> int:
  words = value.strip().split(" ")
  return len(words)

def hash_string(value:str):
  return hashlib.sha256(value.encode('utf-8')).hexdigest()

def get_char_frequency(value: str)-> dict:
  char_dict = {}
  for i in value:
    if i not in char_dict:
      char_dict[i] = 1
    else:
      char_dict[i] += 1
  return char_dict

def is_palindrome(value:str)-> bool:
  case = value.lower()
  reversed_text = case[::-1]
  return reversed_text == case

