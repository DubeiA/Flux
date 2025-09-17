#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Конфігураційний файл для системи генерації РЕАЛІСТИЧНИХ фото звичайних дівчат
Новий workflow з фокусом на автентичність та недосконалості
"""

# Налаштування ComfyUI
COMFYUI_CONFIG = {
    "url": "https://rh4aslx21gq8nr-8188.proxy.runpod.net",
    "timeout": 300,
    "retry_attempts": 3,
    "retry_delay": 5,
    "use_https": True  # Для RunPod завжди HTTPS
}

# Налаштування генерації реалістичних зображень
GENERATION_CONFIG = {
    "batch_size": 100,
    "focus": "realistic_ordinary_girls",
    "style": "authentic_imperfections",
    "prompt_prefix": "s2ms8ng",  # ОБОВ'ЯЗКОВИЙ префікс
    "use_unified_prompt": True,  # Цілісні промпти, не розділені
    "timeout_per_image": 300,
    "pause_between_generations": 1.0
}

# Налаштування файлів
FILE_CONFIG = {
    "output_dir": "generated_images",
    "metadata_dir": "metadata",
    "log_dir": "logs",
    "workflow_file": "ultra_real_girl.json",  # Новий workflow файл
    "log_file": "realistic_girl_generator.log"
}

# Особливості нового workflow
WORKFLOW_CONFIG = {
    "main_prompt_node": 270,  # CLIPTextEncode вузол для промпту
    "seed_node": 295,         # RandomNoise вузол для seed
    "save_node": 30,          # SaveImage вузол
    "sampler_node": 292,      # SamplerCustomAdvanced
    "vae_decode_node": 29,    # VAEDecode
    "model_loader_node": 427, # UnetLoaderGGUF
    "lora_loader_node": 710   # LoraLoaderModelOnly
}

# Особливості реалістичних промптів
REALISTIC_PROMPT_CONFIG = {
    "mandatory_prefix": "s2ms8ng",
    "focus_keywords": [
        "ordinary woman", "authentic", "imperfections", 
        "natural", "realistic", "everyday", "genuine",
        "unpolished", "candid", "amateur", "real"
    ],
    "avoid_keywords": [
        "luxury", "model", "perfect", "studio", "professional",
        "flawless", "idealized", "glamorous", "polished"
    ],
    "required_elements": {
        "subject_type": "ordinary women (not models)",
        "age_range": "twenties to early thirties",
        "body_type": "realistic proportions with imperfections",
        "facial_features": "visible imperfections and asymmetries", 
        "clothing": "home clothes, nothing fancy",
        "setting": "cluttered home environment",
        "camera_style": "selfie/amateur photography",
        "lighting": "natural home lighting",
        "atmosphere": "intimate but authentic"
    }
}

# Логування
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(levelname)s - %(message)s",
    "file_encoding": "utf-8",
    "console_output": True,
    "file_output": True
}
