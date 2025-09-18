from backend.image import sd, comfyui
from backend.util.file import get_config
from backend.util.character_seeds import get_seeds_for_prompts, match_characters_in_prompt, get_character_seeds

width = 512
height = 512

async def generate_image(lines):
    try:
        type = get_config()['address3Type']
        # 获取角色种子映射
        character_seeds = get_seeds_for_prompts()

        if type == 'stable_diffusion_web_ui':
            await sd.generate_images_batch(lines, character_seeds)

        elif type == 'comfyui':
            await comfyui.generate_image(lines, character_seeds)
        else:
            raise ValueError(f"Unknown tool type: {type}")
    except Exception as e:
        print(f"An error occurred: {e}")
        raise

async def generate_images_single(content, i, custom_seed=None):
    try:
        type = get_config()['address3Type']

        # 如果没有提供自定义种子，尝试从内容中匹配角色
        if custom_seed is None:
            character_seeds = get_character_seeds()
            custom_seed = match_characters_in_prompt(content, character_seeds)

        final_seed = custom_seed if custom_seed else 114514191981

        if type == 'stable_diffusion_web_ui':
            await sd.generate_single_image_with_character_seed(content, i, final_seed)
        elif type == 'comfyui':
            await comfyui.generate_single_image(content, i, final_seed)
        else:
            raise ValueError(f"Unknown tool type: {type}")
    except Exception as e:
        print(f"An error occurred: {e}")
        raise

async def generate_character_preview(character_name, description, seed):
    """生成角色预览图片"""
    try:
        # 使用角色描述作为prompt生成预览图
        await generate_images_single(description, f"character_{character_name}_{seed}", seed)
    except Exception as e:
        print(f"Failed to generate character preview: {e}")
        raise
