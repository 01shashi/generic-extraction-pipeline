import json 
from rdflib import Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF, XSD

# BLOCK 1: SET UP IMPORTS AND NAMESPACE
# initialise an empty knowledge graph
g=Graph()

# Define custom S&P global namespaces
# this prevents naming collisions across departments
COMPANY = Namespace("http://spglobal.com/kb/company/")
PROP = Namespace("http://spglobal.com/ontology/property/")

# BLCOK 2: SIMULATE PROMPTIQ DATA EXTRACTION
# mock LLM extraction from an earnings transcripts 
llm_extracted_json="""
{
   "company_name": "Apple_Inc",
    "ceo": "Tim_Cook",
    "ebitda_billion": 30.5,
    "currency": "USD"
}
"""
data=json.loads(llm_extracted_json)

#BLOCK 3: CONSTRUCT THE RDF TRIPLES

# 1. Define the core Subject node using its unique URI identifier
comp_node = COMPANY[data["company_name"]]  # http://spglobal.com/kb/company/Apple_Inc

# 2. Programmatically stitch together the triples (Subject, Predicate, Object)
# Fact A: Company -> has_CEO -> CEO_Node
ceo_node = COMPANY[data["ceo"]]
g.add((comp_node, PROP.has_CEO, ceo_node))

# Fact B: Company -> has_EBITDA -> Numeric Value
ebitda_value = Literal(data["ebitda_billion"], datatype=XSD.float)
g.add((comp_node, PROP.has_EBITDA, ebitda_value))

# Fact C: Company -> reports_in_currency -> Currency String
currency_value = Literal(data["currency"], datatype=XSD.string)
g.add((comp_node, PROP.reports_in_currency, currency_value))

print(f"Successfully injected {len(g)} triples into the Knowledge Graph sandbox.")

# BLOCK 4: QUERY THE GRAPH WITH SPARQL

# Write a SPARQL graph pattern query
# 1. The bulletproof query string (NO hardcoded prefixes!)
sparql_query = """
SELECT ?company ?ceo ?ebitda
WHERE {
    ?company prop:has_CEO ?ceo .
    ?company prop:has_EBITDA ?ebitda .
}
"""

print("\n--- Running SPARQL Query Results ---")

# 2. Pass the namespaces dynamically via initNs
results = g.query(
    sparql_query, 
    initNs={
        "comp": COMPANY, 
        "prop": PROP
    }
)

# 3. Print results
for row in results:
    print(f"Company: {row.company} | CEO: {row.ceo} | EBITDA: {row.ebitda}B")
    
# SERIALIZE AND EXPORT (saving the graph to a standard .ttl file format)
# Serialize to a Turtle file
output_file = "prompt_iq_output.ttl"
g.serialize(destination=output_file, format="turtle")
print(f"\nGraph successfully serialized and exported to: {output_file}")



