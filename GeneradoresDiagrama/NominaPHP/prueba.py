from code2mermaid import code_to_mermaid

code = """
def myfunc(x):
    if x > 0:
        return x
    else:
        return -x

for i in range(3):
    print(myfunc(i))
"""

mermaid_diagram = code_to_mermaid(code, "My Flowchart", orientation="TB")
print(mermaid_diagram)