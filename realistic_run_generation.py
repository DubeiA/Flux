# realistic_run_generation.py
# -*- coding: utf-8 -*-

import os
import sys
import argparse
import logging

from realistic_comfyui_girl_generator import ComfyUIClient

# Підключаємо mega-генератор (новий файл)
try:
    from mega_realistic_girl_prompt_generator import MegaEroticPromptGenerator
    _MEGA = MegaEroticPromptGenerator()
except Exception as e:
    _MEGA = None
    print(f"⚠️ MegaEroticPromptGenerator unavailable: {e}")

# опціонально: конфіг
try:
    from realistic_config import (
        COMFYUI_BASE_URL,
        WORKFLOW_PATH,
        PROMPT_NODE_ID,
        SEED_NODE_ID,
        SAVE_NODE_ID,
    )
except Exception:
    COMFYUI_BASE_URL = os.environ.get("COMFYUI_BASE_URL", "http://127.0.0.1:8188")
    WORKFLOW_PATH = os.environ.get("WORKFLOW_PATH", "ultra_real_girl.json")
    PROMPT_NODE_ID = int(os.environ.get("PROMPT_NODE_ID", "270"))
    SEED_NODE_ID = int(os.environ.get("SEED_NODE_ID", "295"))
    SAVE_NODE_ID = int(os.environ.get("SAVE_NODE_ID", "30"))

logger = logging.getLogger("realistic_runner")
if not logger.handlers:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
    )

def parse_args():
    p = argparse.ArgumentParser(
        description="Запуск генерації реалістичних фото через ComfyUI (з LORE/EXTERNAL промптами)"
    )
    p.add_argument("--count", type=int, default=1, help="Скільки зображень згенерувати")
    p.add_argument("--base-url", type=str, default=COMFYUI_BASE_URL, help="URL ComfyUI")
    p.add_argument("--workflow", type=str, default=WORKFLOW_PATH, help="Шлях до UI workflow JSON")
    p.add_argument("--prompt-node", type=int, default=PROMPT_NODE_ID, help="ID ноди з промптом (CLIPTextEncode)")
    p.add_argument("--seed-node", type=int, default=SEED_NODE_ID, help="ID ноди з seed (RandomNoise)")
    p.add_argument("--save-node", type=int, default=SAVE_NODE_ID, help="ID ноди SaveImage")
    p.add_argument("--seed", type=int, default=None, help="Фіксований сид (якщо не задано — випадковий для кожного)")
    return p.parse_args()

def _build_prompt_pair() -> dict:
    """Повертає {"lore","external"}. Якщо mega-генератор недоступний — fallback."""
    if _MEGA:
        pair = _MEGA.generate_pair()
    else:
        pair = {
            "lore": (
                "CHARACTER LORE BUILDER\n"
                "Subject: early thirties female, average\n"
                "Profession: office clerk\nStatus: single\n"
                "Context: evening after work\nHome: laundry basket, coffee mug, uneven lamp glow + weak daylight\n"
                "Imperfections: fine wrinkles, visible pores\n"
                "Psychological Detail: loneliness\nSexual Energy: suggestion, not exposure\n"
                "Ambient: distant TV hum\nMicro-motion cue: barely perceptible breath lift in chest"
            ),
            "external": (
                "s2ms8ng, half body candid front shot of an early thirties, average, single office clerk, captured on cheap phone. "
                "Scene: living room at evening, with laundry basket and coffee mug. "
                "Lighting: uneven lamp glow + weak daylight, imperfect, phone-like. "
                "Composition: slightly tilted, uncentered framing, raw realism, micro glare. "
                "Appearance: fine wrinkles, visible pores, messy bun, loose cotton shirt and sweatpants. "
                "Pose: leaning forward slightly, hand near waistline. "
                "Expression: faint smile, parted glossy lips, gaze into lens. "
                "Texture & Fabric: fabric stretching naturally over chest. "
                "Mood: intimacy through imperfection, suggestion not exposure."
            )
        }
    # дубль-гарантія префікса
    if not pair["external"].lower().startswith("s2ms8ng"):
        pair["external"] = "s2ms8ng, " + pair["external"]
    return pair

def main():
    args = parse_args()

    logger.info("🚀 ГЕНЕРАТОР РЕАЛІСТИЧНИХ ФОТО ЗВИЧАЙНИХ ДІВЧАТ")
    logger.info("============================================================")
    logger.info("🎯 Фокус: автентичність, недосконалості, домашня атмосфера")
    logger.info("🔗 Новий workflow з цілісними промптами")
    logger.info("📋 Обов'язковий префікс: 's2ms8ng'")
    logger.info("============================================================")

    client = ComfyUIClient(
        base_url=args.base_url,
        workflow_path=args.workflow,
        prompt_node_id=args.prompt_node,
        seed_node_id=args.seed_node,
        save_node_id=args.save_node,
        out_dir_images="generated_images",
        out_dir_meta="metadata",
        out_dir_logs="logs",
    )

    logger.info(f"🔗 Підключення до ComfyUI: {args.base_url}")
    logger.info(f"✅ Workflow файл: {args.workflow}")
    logger.info(f"➡️ Ноди: prompt={args.prompt_node}, seed={args.seed_node}, save={args.save_node}")
    logger.info(f"🚀 Починаємо генерацію {args.count} зображень")

    success = 0
    for i in range(args.count):
        logger.info("============================================================")
        logger.info(f"🟣 Генерація #{i+1}/{args.count}")

        pair = _build_prompt_pair()
        external = pair["external"]
        lore = pair["lore"]

        # прев’ю в лог
        prev = (external[:160] + "...") if len(external) > 160 else external
        logger.info(f"🎯 EXTERNAL: {prev}")

        try:
            result = client.generate_one(idx=i, prompt_text=external, seed=args.seed)

            if result.get("saved_files"):
                success += 1
                logger.info("✅ Збережено файли:")
                for pth in result["saved_files"]:
                    logger.info(f"    • {pth}")
            else:
                logger.warning("⚠️ Зображень не повернуто (перевір логи /history у ComfyUI).")

            # дописуємо LORE у той самий txt
            try:
                if result.get("txt_path"):
                    with open(result["txt_path"], "a", encoding="utf-8") as tf:
                        tf.write("\n\n--- INTERNAL LORE (not for model) ---\n")
                        tf.write(lore)
                    logger.info(f"📝 Дописано LORE → {result['txt_path']}")
            except Exception as e:
                logger.warning(f"Не вдалось дописати LORE у {result.get('txt_path')}: {e}")

            if result.get("meta_path"):
                logger.info(f"📋 Metadata JSON: {result['meta_path']}")

        except Exception as e:
            logger.error(f"❌ Помилка генерації #{i+1}: {e}")

    logger.info("============================================================")
    logger.info(f"🎉 Завершено: успішно {success}/{args.count}")
    logger.info("📁 Зображення: generated_images")
    logger.info("📁 Метадані:  metadata")

if __name__ == "__main__":
    sys.exit(main())
