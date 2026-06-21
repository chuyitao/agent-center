# -*-coding:utf-8-*-
import pandas as pd
from ragas import evaluate
from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_precision,
    context_recall
)
from datasets import Dataset
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.chat_models import ChatOllama
from langchain_community.embeddings import OllamaEmbeddings
import json, os
from dotenv import load_dotenv, find_dotenv
load_dotenv(find_dotenv())

with open("rag_evaluate_data.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print(f'data--》{len(data)}')
eval_data = {
    "question": [item["question"] for item in data],
    "answer": [item["answer"] for item in data],
    "contexts": [item["context"] for item in data],
    "ground_truth": [item["ground_truth"] for item in data]
}
dataset = Dataset.from_dict(eval_data)
print(f'dataset--》{dataset}')

llm = ChatOllama(model="qwen2.5:7b", base_url='http://localhost:11434')
embeddings = OllamaEmbeddings(model="mxbai-embed-large",base_url='http://localhost:11434')

result = evaluate(
    dataset=dataset,
    metrics=[
        faithfulness,
        answer_relevancy,
        context_precision,
        context_recall
    ],
    llm=llm,
    embeddings=embeddings
)

print("RAGAS评估结果：")
print(result)
