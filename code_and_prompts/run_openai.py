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

if __name__ == '__main__':
    source_path = sys.argv[1]
    
    # design prompts
    prompt_str = get_prompts(source_path)
    
    # Repeat
    max_retries = 10
    retry_delay = 10  # 秒
    attempt = 0
    while attempt < max_retries:
        try:
            print("\n" + "=" * 20 + f" try {attempt + 1} times" + "=" * 20 + "\n")
            stream = client.chat.completions.create(
                model=llm_model_name,
                messages=[{"role": "user",
                            "content": prompt_str + code_str}],
                # enable_thinking
                extra_body={
                    "enable_thinking": True
                },
                stream=True
            )
            break

        except openai.APIError as e:
            error_type = getattr(e, "type", "")
            error_code = getattr(e, "code", "")
            error_message = str(e)

            print(f"OpenAI API returned an API Error: {error_message}")
            print(f"Error_code: {error_type}, Error_type: {error_code}")

            if "overloaded" in error_message.lower() or error_type in ["server_error", "service_unavailable"]:
                print(f"Wait {retry_delay} Sleeping...\n")
                attempt += 1
                time.sleep(retry_delay)
            elif error_type in ["tokens", "requests", "invalid_request_error"]:
                print(f"Wait {retry_delay} Sleeping...\n")
                attempt = max_retries
                time.sleep(retry_delay)
            else:
                print("Return for max retries.")
                raise e
    if attempt >= max_retries:
        print("Return for max retries.")
        return
    
    print("\n" + "=" * 20 + "Reasoning" + "=" * 20 + "\n")
    answer_content_file = open(answer_content_file_path, "w", encoding="utf-8")
    answer_content_file.close()

    try:
        for chunk in stream:
            if not getattr(chunk, 'choices', None):
                print("\n" + "=" * 20 + "Token" + "=" * 20 + "\n")
                print(chunk.usage)
                continue

            delta = chunk.choices[0].delta

            if not getattr(delta, 'content', None):
                continue

            if not getattr(delta, 'reasoning_content', None) and not is_answering:
                print("\n" + "=" * 20 + "Total" + "=" * 20 + "\n")
                is_answering = True

            if getattr(delta, 'reasoning_content', None):
                reasoning_content.append(delta.reasoning_content)
            if getattr(delta, 'content', None):
                answer_content.append(delta.content)
    except openai.APIError as e:
        print("Streaming break:", str(e))

    print("\n" + "=" * 20 + "Write" + "=" * 20 + "\n")
    with open(answer_content_file_path, "w", encoding="utf-8") as f:
        f.write("".join(answer_content))
    return
    
    