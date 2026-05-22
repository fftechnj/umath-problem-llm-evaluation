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

def get_inference_prompts(source_file_path):
    reasoning_content = ""
    answer_content = ""
    is_answering = False

    llm_model_name = "samplecode_llm"

    # return directly
    answer_content_file_path = source_file_path + "." + llm_model_name + ".answer"
    reasoning_content_file_path = source_file_path + "." + llm_model_name + ".reasoning"
    if os.path.exists(answer_content_file_path) and os.path.exists(reasoning_content_file_path):
        return ""
    print(source_file_path)

    code_file = open(source_file_path, 'r', encoding='utf-8')
    code_lines = code_file.read().splitlines()
    code_str = '\n'.join(code_lines) + '\n'

    # Save openai
    rols_str = "Assume you are a highly experienced university mathematics professor, well-versed in ad-vanced mathematics, linear algebra, differential equations, statistics, and probability theory."
    task_str = "You are tasked with solving the following university-level mathematics problem accurately and clearly."
    reasoning_str = "Please reason through the problem step by step and explain all key steps, ensuring clarity and adherence to mathematical principles."
    tutor_str = "As a professor, guide the student with a pedagogical tone. Break down the solution clearly and ensure that the student understands both the underlying concepts and the reasoning process."

    golden_answer_file = source_file_path.replace(".problem_statement", ".golden_answer")
    if not os.path.exists(golden_answer_file):
        print("Error: file not exist.-----", golden_answer_file)
        return ""
    format_str = "Use LaTeX to format all mathematical expressions. " + \
            "At the end of your response, write the final answers in order for all problems." + \
            "Do not include any additional text after the final answers." + \
            "You must use the exact keyword ('Final Answers') with the following format:\n\n" + \
            "Final Answers:\n" + \
            "1. \\boxed{...}\n" + \
            "2. \\boxed{...}\n" + \
            "...\n\n"
    
    # concat the prompts
    prompt_str = rols_str + " " + task_str + " " + reasoning_str + " " + tutor_str + " " + format_str + \
         " The problem statement is as follows:"
         
    return prompt_str
    