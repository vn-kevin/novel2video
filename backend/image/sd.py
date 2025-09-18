import json
import logging
import os
import asyncio

import requests
import base64

from backend.util.constant import image_dir
from backend.util.file import get_config
from backend.util.character_seeds import get_seeds_for_prompts, match_characters_in_prompt, get_character_seeds


async def generate_image(prompt: str, seed: int, width: int, height: int, order):
    try:
        url = get_config()['address3']
        payload = {
            "prompt": prompt + "intricate details, master piece",
            "negative_prompt": "ng_deepnegative_v1_75t,badhandv4 (worst quality:2),(low quality:2),(normal quality:2),lowres,bad anatomy,normal quality,((monochrome)),((grayscale)),(painting by bad-artist-anime:0.9), (painting by bad-artist:0.9), watermark, text, error, blurry, jpeg artifacts, cropped, worst quality, low quality, normal quality, jpeg artifacts, signature, watermark, username, artist name,deformed,distorted,disfigured,doll,poorly drawn,bad anatomy,wrong anatomy,bad hand,bad fingers,NSFW",
            "sampler_name": "DPM++ 2M",
            "scheduler": "Karras",
            "cfg_scale": 7,
            "steps": 25,
            "width": width,
            "height": height,
            # "override_settings": {
                # "sd_model_checkpoint":"xl_Dream Anime XL _ 筑梦动漫XL_v4.0 - 余晖缱绻_Dream Anime XL _ 筑梦动漫XL_v4.0 - 余晖缱绻",
                # "sd_vae": "None",
            # },
            "seed": seed if seed > 0 else -1,
            "enable_hr": True,
            "hr_scale": 2,
            "denoising_strength": 0.7,
            "hr_upscaler": "R-ESRGAN 4x+",
            "hr_resize_x": 1024,
            "hr_resize_y": 1024,
            "hr_sampler_name": "Euler",
            "hr_second_pass_steps":15,
        }
        # "scheduler": "Simple",
        # "forge_additional_modules": [
        #     "E:\\sd\\FORGE-V2-\\forge\\models\\VAE\\ae.safetensors",
        #     "E:\\sd\\FORGE-V2-\\forge\\models\\VAE\\clip_l.safetensors",
        #     "E:\\sd\\FORGE-V2-\\forge\\models\\VAE\\t5xxl_fp16.safetensors",
        # ],
    except Exception as e:
        logging.error(e)
        return

    try:
        response = requests.post(f"{url}/sdapi/v1/txt2img", json=payload)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        logging.error(f"Failed to make request: {e}")
        return

    try:
        response_data = response.json()
    except json.JSONDecodeError as e:
        logging.error(f"Failed to decode JSON response: {e}")
        return

    images = response_data.get("images")
    if not images:
        logging.error("No images found in response")
        return

    try:
        image_data = base64.b64decode(images[0])
    except (IndexError, base64.binascii.Error) as e:
        logging.error(f"Failed to decode image: {e}")
        return

    if not os.path.exists(image_dir):
        os.makedirs(image_dir)
    output_filename = os.path.join(image_dir, f"{order}.png")

    try:
        with open(output_filename, "wb") as image_file:
            image_file.write(image_data)
    except IOError as e:
        logging.error(f"Failed to write image file: {e}")
        return

    logging.info(f"Image saved to {output_filename}")

async def generate_images_batch(lines, character_seeds=None):
    """批量生成图片，支持角色种子"""

    # SD通常不支持太高的并发，所以逐个生成
    for i, prompt in enumerate(lines):
        # 获取对应的种子
        seed = character_seeds.get(i, 114514191981) if character_seeds else 114514191981

        # 逐个生成图片
        await generate_image(prompt, seed, 512, 512, i)

        # 添加小延迟避免服务器压力
        await asyncio.sleep(0.5)

async def generate_single_image_with_character_seed(prompt: str, order, custom_seed=None):
    """生成单张图片，支持角色种子自动匹配"""

    # 如果没有提供自定义种子，尝试从内容中匹配角色
    if custom_seed is None:
        character_seeds = get_character_seeds()
        custom_seed = match_characters_in_prompt(prompt, character_seeds)

    final_seed = custom_seed if custom_seed else 114514191981

    await generate_image(prompt, final_seed, 512, 512, order)

# {
#     "prompt": "",
#     "negative_prompt": "",
#     "styles": [
#         "string"
#     ],
#     "seed": -1,
#     "subseed": -1,
#     "subseed_strength": 0,
#     "seed_resize_from_h": -1,
#     "seed_resize_from_w": -1,
#     "sampler_name": "string",
#     "scheduler": "string",
#     "batch_size": 1,
#     "n_iter": 1,
#     "steps": 50,
#     "cfg_scale": 7,
#     "width": 512,
#     "height": 512,
#     "restore_faces": true,
#     "tiling": true,
#     "do_not_save_samples": false,
#     "do_not_save_grid": false,
#     "eta": 0,
#     "denoising_strength": 0,
#     "s_min_uncond": 0,
#     "s_churn": 0,
#     "s_tmax": 0,
#     "s_tmin": 0,
#     "s_noise": 0,
#     "override_settings": {},
#     "override_settings_restore_afterwards": true,
#     "refiner_checkpoint": "string",
#     "refiner_switch_at": 0,
#     "disable_extra_networks": false,
#     "firstpass_image": "string",
#     "comments": {},
#     "enable_hr": false,
#     "firstphase_width": 0,
#     "firstphase_height": 0,
#     "hr_scale": 2,
#     "hr_upscaler": "string",
#     "hr_second_pass_steps": 0,
#     "hr_resize_x": 0,
#     "hr_resize_y": 0,
#     "hr_checkpoint_name": "string",
#     "hr_sampler_name": "string",
#     "hr_scheduler": "string",
#     "hr_prompt": "",
#     "hr_negative_prompt": "",
#     "force_task_id": "string",
#     "sampler_index": "Euler",
#     "script_name": "string",
#     "script_args": [],
#     "send_images": true,
#     "save_images": false,
#     "alwayson_scripts": {},
#     "infotext": "string"
# }