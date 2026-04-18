import urllib.request 
import json

def call_ollama(payload):
    """Helper function to call the local Ollama API."""
    url = "http://localhost:11434/api/chat"
    req = urllib.request.Request(
        url, 
        data=json.dumps(payload).encode('utf-8'), 
        headers={'Content-Type': 'application/json'}
    )
    with urllib.request.urlopen(req) as response:
        return json.loads(response.read().decode('utf-8'))