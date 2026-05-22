import openai
import os
import re
import json
import shutil
import xml.etree.ElementTree as ET
import time
import sys
import itertools

client = openai.OpenAI(
    api_key=os.getenv("SAMPLECODE_API_KEY"),
    base_url="samplecode_url"
)
    
def get_evaluation_prompts(source_file_path):
    reasoning_content = []
    answer_content = []
    is_answering = False

    llm_model_name = "samplecode_llm"

    answer_content_file_path = source_file_path + "." + llm_model_name + ".eval_answer"
    reasoning_content_file_path = source_file_path + "." + llm_model_name + ".eval_reasoning"
    answer_content_file_path = answer_content_file_path.replace(".problem_statement", ".evaluation")
    reasoning_content_file_path = reasoning_content_file_path.replace(".problem_statement", ".evaluation")
    if os.path.exists(answer_content_file_path):
        return ""
    print(source_file_path)

    code_file = open(source_file_path, 'r', encoding='utf-8')
    code_lines = code_file.read().splitlines()
    code_lines = [line.rstrip() for line in code_lines if line.strip()]
    code_str = '\n'.join(code_lines) + '\n'

    golden_answer_path = source_file_path.replace(".problem_statement", ".golden_answer")
    if not os.path.exists(golden_answer_path):
        print("Error: file not exist.-----", golden_answer_path)
        return ""
    golden_answer_file = open(golden_answer_path, 'r', encoding='utf-8')
    golden_lines = golden_answer_file.read().splitlines()
    golden_lines = [line.rstrip() for line in golden_lines if line.strip()]
    golden_str = '\n'.join(golden_lines) + '\n'

    # Save openai
    rols_str = "You are an expert mathematics evaluator. "
    task_str = "You will be shown a university-level math problem, the correct golden answer " + \
            "and the final answers given by several AI models. " + \
            "Your task is to compare each model's final answer with the golden answer, and grade it accordingly.\n"
    
    # sub-problems
    scoring_str = "Scoring rules:\n" + \
        "- If the model's answer is mathematically equivalent to the golden answer, mark it as correct. " + \
        "- Give 100 points if the answer is correct, otherwise 0.\n" + \
        "- Do not penalize the model for formatting or notation differences as long as the math is correct and unambiguous.\n"
    format_str = "Please output your evaluation using the following exact format:\n\n" +\
            "Evaluation Results:\n" + \
            "Model 1: score=100, correct=1/1\n" + \
            "Model 2: score=0, correct=0/1\n" + \
            "...\n\n" + \
            "Strict output instructions:\n" + \
            "- Use exactly the phrase 'Evaluation Results:' as the heading (case-sensitive).\n" + \
            "- Do not include any additional comments, summaries, or explanation.\n" + \
            "- Do not use any other headings or phrases.\n" + \
            "- Do not add any text after the final model evaluation line.\n\n"

    # concat the prompts
    prompt_str = rols_str + task_str + scoring_str + format_str
    prompt_str += "----\n" + "Problem Statement:\n" + code_str + "\n\n"
    prompt_str += "Golden Answer:\n" + golden_str.strip() + "\n\n"

    # model result
    models_answer_str = ""
    model_names = ["claude-3-5-haiku-20241022", "gpt-4o-mini", "deepseek-v3", "gpt-4.1", 
    "o3-mini", "deepseek-v3.2", "qwen-plus-2025-04-28", "deepseek-r1", "o4-mini", "kimi-k2.5", "qwen3.5-plus"]
    for mi in range(len(model_names)):
        model_name = model_names[mi]
        model_solution_path = source_file_path.replace(".problem_statement", ".final_answer") + "." + model_name + ".solution"
        if not os.path.exists(model_solution_path):
            print("Error: file not exist.-----", model_solution_path)
            continue
        model_solution_file = open(model_solution_path, 'r', encoding='utf-8')
        model_solution_lines = model_solution_file.read().splitlines()
        model_solution_lines = [line.rstrip() for line in model_solution_lines if line.strip()]
        answer_str = '\n'.join(model_solution_lines) + '\n'
        prompt_str += "Model " + str(mi + 1) + " Answer:\n" + answer_str.strip() + "\n\n"
    prompt_str += "----\n"
    
    return prompt_str
