import os

# Tests must opt in explicitly and inject a fake transport.
os.environ["BAHI_LLM"] = "off"
