from config import require_env
from getpass import getpass
import os
import replicate
from datetime import datetime
import json
import openai


openai.organization = "org-InCVIbXq8850maXkGY9aLFCC"
openai.api_key=require_env("OPENAI_API_KEY")
response = openai.Model.list()
# with open('test_file.txt', 'a') as file:
#     file.write(json.dumps(response, indent=4))
#     file.write('\n\n')

for item in response["data"]:
    print(item["root"])