import spacy
from rdflib import Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF, XSD

# ==========================================
# PHASE 1: NLP EXTRACTION (spaCy Layer)
# ==========================================

#1. set up the rule based extractor 
nlp=spacy.blank("en")
ruler= nlp.add_pipe("entity_ruler")

# define business rules for extraction
patterns = [
    {"label": "COMPANY", "pattern": "Apple Inc."},
    {"label": "TICKER", "pattern": "AAPL"},
    {"label": "CURRENCY", "pattern": "USD"}
]
ruler.add_patterns(patterns)

#2 Process incoming document text 
incoming_text= "Analysis report for Apple Inc. trading under ticker AAPL. All values in USD."
doc=nlp(incoming_text)

# Extract findings into a clean local dictionary 
extracted_data ={}
for entity in doc.ents:
    extracted_data[entity.label_]= entity.text.replace(" ", "_")
print("--- Step 1: spaCy Extraction Complete ---")
print(extracted_data)

# ==========================================
# PHASE 2: GRAPH INGESTION (rdflib Layer)
# ==========================================

# 1. Initialise graph and namespaces
g= Graph()
COMP_NS = Namespace("http://spglobal.com/kb/company/")
PROP_NS = Namespace("http://spglobal.com/ontology/property/")

print("\n--- Step 2: Mapping Entities to RDF Triples ---")

#2 Dynamically build triples if the entities were found by spacy
if "COMPANY" in extracted_data and "TICKER" in extracted_data:
    # define subject and object nodes using URIs 
    company_uri= COMP_NS[extracted_data["COMPANY"]]
    ticker_uri= COMP_NS[extracted_data["TICKER"]]

g.add((company_uri, PROP_NS.has_Ticker, ticker_uri))


if "CURRENCY" in extracted_data:
    currency_literal=Literal(extracted_data["CURRENCY"], datatype=XSD.string)
    g.add((company_uri, PROP_NS.reports_in_currency, currency_literal))

print(f"Successfully generated {len(g)} interconnected triples.")

# ==========================================
# PHASE 3: EXPORT & SERIALIZATION
# ==========================================

# Bind prefixes explicitly so the Turtle file doesn't use random tags like ns1
g.bind("company", COMP_NS)
g.bind("prop", PROP_NS)

output_file = "integrated_output.ttl"
g.serialize(destination=output_file, format="turtle")
print(f"\n--- Step 3: Pipeline Exported to {output_file} ---")