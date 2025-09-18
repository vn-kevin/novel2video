import json
import os
import logging
import re

from backend.util.constant import character_dir, prompts_en_dir

def get_character_seeds():
    """读取角色种子数据"""
    try:
        character_file = os.path.join(character_dir, 'characters.txt')
        if not os.path.exists(character_file):
            return {}

        with open(character_file, 'r', encoding='utf-8') as file:
            character_map = json.load(file)

        # 构建角色名到种子的映射
        seed_map = {}
        for name, data in character_map.items():
            if isinstance(data, dict) and 'seed' in data:
                seed_map[name] = data['seed']

        return seed_map
    except Exception as e:
        logging.error(f"Failed to get character seeds: {e}")
        return {}

def match_characters_in_prompt(prompt_text, character_seeds):
    """在prompt中匹配角色并返回对应的种子"""
    matched_seed = None

    for character_name, seed in character_seeds.items():
        # 使用正则表达式进行更精确的匹配
        # 支持中文角色名的模糊匹配
        if character_name in prompt_text:
            matched_seed = seed
            logging.info(f"Found character '{character_name}' in prompt, using seed {seed}")
            break

    return matched_seed

def get_seeds_for_prompts():
    """为所有英文提示词匹配角色种子"""
    try:
        character_seeds = get_character_seeds()
        if not character_seeds:
            return {}

        # 读取英文提示词目录下的所有文件
        if not os.path.exists(prompts_en_dir):
            return {}

        prompt_seeds = {}

        for filename in sorted(os.listdir(prompts_en_dir)):
            if filename.endswith('.txt'):
                file_path = os.path.join(prompts_en_dir, filename)
                try:
                    with open(file_path, 'r', encoding='utf-8') as file:
                        prompt_content = file.read()

                    # 从文件名提取索引
                    match = re.match(r'(\d+)\.txt', filename)
                    if match:
                        index = int(match.group(1))
                        matched_seed = match_characters_in_prompt(prompt_content, character_seeds)
                        if matched_seed:
                            prompt_seeds[index] = matched_seed

                except Exception as e:
                    logging.error(f"Failed to read prompt file {filename}: {e}")

        return prompt_seeds

    except Exception as e:
        logging.error(f"Failed to get seeds for prompts: {e}")
        return {}