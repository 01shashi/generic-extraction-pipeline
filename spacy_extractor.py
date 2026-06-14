#  THIS MODULE IS OPTIMIZED FOR DETERMINISTIC PROMPTIQ EXTRACTION 

import spacy

# 1. Initialize a blank English NLP pipeline
# We use blank because we don't need a heavy AI model; we are using strict rules.
nlp = spacy.blank("en")

# 2. Add the Entity Ruler to the pipeline
ruler = nlp.add_pipe("entity_ruler")

# 3. Define the strict business rules (Patterns)
# In production, these might be loaded from a massive company database
patterns = [
    {"label": "ORG", "pattern": "Apple Inc."},
    {"label": "STOCK_TICKER", "pattern": "AAPL"},
    {"label": "CURRENCY", "pattern": "USD"},
    {"label": "FINANCIAL_METRIC", "pattern": "EBITDA"}
]

# Inject the rules into the ruler
ruler.add_patterns(patterns)

# 4. The raw text (Imagine this is OCR text from a PDF)
raw_text = "Apple Inc. reported that its EBITDA was extremely strong this quarter. The stock (AAPL) rose sharply in USD."

print("Processing document...\n")
doc = nlp(raw_text)

# 5. Extract and print the guaranteed entities
print("--- Extracted Entities ---")
for entity in doc.ents:
    print(f"Text Found: '{entity.text}' | System Tag: {entity.label_}")