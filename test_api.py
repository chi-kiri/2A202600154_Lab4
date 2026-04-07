# import os
# from dotenv import load_dotenv
# from langchain_openai import ChatOpenAI
# load_dotenv()
# llm = ChatOpenAI(model="gpt-4o-mini")
# response = llm.invoke("Xin chào?")
# print(response.content)


import os
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic

load_dotenv()

llm = ChatAnthropic(model="claude-3-haiku-20240307")

response = llm.invoke("Xin chào?")
print(response.content)