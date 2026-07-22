from code2mermaid import code_to_mermaid

# Generate Mermaid diagram from your Python file
mermaid_code = code_to_mermaid("xd.py", "My Flowchart", orientation="TB")

# Save to file
with open("diagrama.mmd", "w", encoding="utf-8") as f:
    f.write(mermaid_code)

print(mermaid_code)