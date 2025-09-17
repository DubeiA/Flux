# realistic_comfyui_girl_generator.py
# -*- coding: utf-8 -*-
"""
Компонент для генерації реалістичних фото через ComfyUI API.

Основне:
- Стабільна HTTP-сесія + постійний client_id (швидші наступні кадри)
- Конвертація UI-експорту workflow (nodes/links) → API prompt (class_type + inputs)
- Підстановка PROMPT у CLIPTextEncode, SEED у RandomNoise, filename_prefix у SaveImage
- Запит у /prompt з client_id, очікування через /history, завантаження через /view
- Збереження метаданих + .txt із промптом
- Гарантія префікса "s2ms8ng," на кожному промпті
- Сумісність: generate_one(...) і generate_batch(...)

Очікується, що детальні промпти ти береш із MegaEroticPromptGenerator:
- external → у ComfyUI
- lore → можеш дописати у .txt у раннері
"""

import os
import json
import time
import uuid
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional, Callable

import requests

# --- Конфіг ---
try:
    from realistic_config import (
        COMFYUI_BASE_URL as _COMFYUI_BASE_URL,
        WORKFLOW_PATH as _WORKFLOW_PATH,
        PROMPT_NODE_ID as _PROMPT_NODE_ID,
        SEED_NODE_ID as _SEED_NODE_ID,
        SAVE_NODE_ID as _SAVE_NODE_ID,
    )
except Exception:
    _COMFYUI_BASE_URL = os.environ.get("COMFYUI_BASE_URL", "http://127.0.0.1:8188")
    _WORKFLOW_PATH = os.environ.get("WORKFLOW_PATH", "ultra_real_girl.json")
    _PROMPT_NODE_ID = int(os.environ.get("PROMPT_NODE_ID", "270"))
    _SEED_NODE_ID = int(os.environ.get("SEED_NODE_ID", "295"))
    _SAVE_NODE_ID = int(os.environ.get("SAVE_NODE_ID", "30"))

# --- Підключення mega-генератора (для сумісності generate_batch) ---
def _fallback_pair() -> dict:
    return {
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
        ),
    }

try:
    from mega_realistic_girl_prompt_generator import MegaEroticPromptGenerator
    _MEGA = MegaEroticPromptGenerator()
    def build_realistic_prompt_pair() -> dict:
        pair = _MEGA.generate_pair()  # {"lore","external"}
        # дубль-гарантія префікса на external
        if not str(pair.get("external","")).lower().startswith("s2ms8ng"):
            pair["external"] = "s2ms8ng, " + pair["external"]
        return pair
except Exception as e:
    print(f"⚠️ MegaEroticPromptGenerator unavailable: {e}")
    def build_realistic_prompt_pair() -> dict:
        return _fallback_pair()

# --- Логи ---
logger = logging.getLogger("realistic_comfyui_girl_generator")
if not logger.handlers:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")


def _normalize_base_url(url: str) -> str:
    url = (url or "").strip().rstrip("/")
    if not url.startswith(("http://", "https://")):
        if ".proxy.runpod.net" in url:
            return "https://" + url
        return "http://" + url
    return url


class ComfyUIClient:
    """Сумісний клієнт (має generate_one і generate_batch)."""

    def __init__(
        self,
        base_url: str = _COMFYUI_BASE_URL,
        workflow_path: str = _WORKFLOW_PATH,
        prompt_node_id: int = _PROMPT_NODE_ID,
        seed_node_id: int = _SEED_NODE_ID,
        save_node_id: int = _SAVE_NODE_ID,
        out_dir_images: str = "generated_images",
        out_dir_meta: str = "metadata",
        out_dir_logs: str = "logs",
        timeout: int = 60,
    ):
        self.base_url = _normalize_base_url(base_url)
        self.workflow_path = workflow_path
        self.prompt_node_id = prompt_node_id
        self.seed_node_id = seed_node_id
        self.save_node_id = save_node_id
        self.timeout = timeout

        os.makedirs(out_dir_images, exist_ok=True)
        os.makedirs(out_dir_meta, exist_ok=True)
        os.makedirs(out_dir_logs, exist_ok=True)

        self.out_dir_images = out_dir_images
        self.out_dir_meta = out_dir_meta
        self.out_dir_logs = out_dir_logs

        # Завантажуємо UI-workflow
        self.base_workflow = self.load_workflow_from_file(self.workflow_path)

        # Стабільна сесія та client_id ДО пінгу
        self.client_id = f"gen-{uuid.uuid4()}"
        self.http = requests.Session()

        # Перевіряємо підключення
        self._ping()

    # ---------- I/O ----------
    def load_workflow_from_file(self, path: str) -> dict:
        if not os.path.exists(path):
            raise FileNotFoundError(f"Workflow file not found: {path}")
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if "nodes" not in data:
            raise ValueError("Workflow JSON does not look like a UI export (missing 'nodes').")
        logger.info(f"✅ Новий workflow завантажено з {path}")
        logger.info(f"📊 Workflow містить {len(data.get('nodes', []))} вузлів")
        return data

    def _ping(self) -> None:
        try:
            # Легкий GET на базовий корінь
            resp = self.http.get(f"{self.base_url}", timeout=10)
            code = resp.status_code
            if code in (200, 404):
                logger.info(f"✅ Підключення до ComfyUI успішне! {self.base_url}")
            else:
                logger.warning(f"ℹ️ ComfyUI відповів кодом {code}, але продовжуємо.")
        except Exception as e:
            raise RuntimeError(f"Не вдалося підключитися до ComfyUI за адресою {self.base_url}: {e}")

    # ---------- UI → API конвертація ----------
    def ui_to_api_prompt(self, ui_graph: dict) -> dict:
        nodes = ui_graph.get("nodes", [])
        links = ui_graph.get("links", [])

        incoming = {}
        for link in (links or []):
            try:
                _, src_id, src_slot, dst_id, dst_slot, *_ = link
            except Exception:
                continue
            incoming.setdefault(dst_id, {})[dst_slot] = (src_id, src_slot)

        api: Dict[str, Dict[str, Any]] = {}
        for n in nodes:
            nid = str(n["id"])
            ntype = n.get("type")
            api[nid] = {"class_type": ntype, "inputs": {}}

            inputs_def = n.get("inputs", [])
            widgets = n.get("widgets_values", [])

            # зв'язки за індексами інпутів
            for idx, inp in enumerate(inputs_def):
                name = inp.get("name")
                if name is None:
                    continue
                if (n["id"] in incoming) and (idx in incoming[n["id"]]):
                    src_id, src_slot = incoming[n["id"]][idx]
                    api[nid]["inputs"][name] = [str(src_id), src_slot]

            # найтиповіші мапінги widgets_values → inputs
            if ntype == "CLIPTextEncode" and widgets:
                api[nid]["inputs"]["text"] = widgets[0]

            elif ntype in ("RandomNoise", "RandomNoiseGenerator") and widgets:
                api[nid]["inputs"]["seed"] = widgets[0]
                api[nid]["inputs"]["noise_seed"] = widgets[0]

            elif ntype == "SaveImage" and widgets:
                api[nid]["inputs"]["filename_prefix"] = widgets[0]

            elif ntype == "VAELoader" and widgets:
                api[nid]["inputs"]["vae_name"] = widgets[0]

            elif ntype in ("UNetLoader", "UnetLoaderGGUF") and widgets:
                if len(widgets) >= 1:
                    api[nid]["inputs"]["unet_name"] = widgets[0]

            elif ntype in ("CKPTLoader", "CheckpointLoaderSimple") and widgets:
                if len(widgets) >= 1:
                    api[nid]["inputs"]["ckpt_name"] = widgets[0]

            elif ntype in ("DualCLIPLoader",) and widgets:
                if len(widgets) >= 1: api[nid]["inputs"]["clip_name1"] = widgets[0]
                if len(widgets) >= 2: api[nid]["inputs"]["clip_name2"] = widgets[1]
                if len(widgets) >= 3: api[nid]["inputs"]["type"] = widgets[2]
                if len(widgets) >= 4: api[nid]["inputs"]["device"] = widgets[3]

            elif ntype in ("KSamplerSelect",) and widgets:
                if len(widgets) >= 1: api[nid]["inputs"]["sampler_name"] = widgets[0]

            elif ntype in ("BasicScheduler",) and widgets:
                if len(widgets) >= 1: api[nid]["inputs"]["scheduler"] = widgets[0]
                if len(widgets) >= 2: api[nid]["inputs"]["steps"] = widgets[1]
                if len(widgets) >= 3: api[nid]["inputs"]["denoise"] = widgets[2]

            elif ntype in ("EmptyLatentImage",) and widgets:
                if len(widgets) >= 1: api[nid]["inputs"]["width"] = widgets[0]
                if len(widgets) >= 2: api[nid]["inputs"]["height"] = widgets[1]
                if len(widgets) >= 3: api[nid]["inputs"]["batch_size"] = widgets[2]

            elif ntype in ("FluxResolutionNode",) and widgets:
                if len(widgets) >= 1: api[nid]["inputs"]["megapixel"] = widgets[0]
                if len(widgets) >= 2: api[nid]["inputs"]["aspect_ratio"] = widgets[1]
                if len(widgets) >= 3: api[nid]["inputs"]["divisible_by"] = widgets[2]
                if len(widgets) >= 4: api[nid]["inputs"]["custom_ratio"] = widgets[3]

            elif ntype in ("FluxGuidance",) and widgets:
                if len(widgets) >= 1: api[nid]["inputs"]["guidance"] = widgets[0]

            elif ntype in ("CFGGuider",) and widgets:
                if len(widgets) >= 1: api[nid]["inputs"]["cfg"] = widgets[0]

            elif ntype in ("LoraLoaderModelOnly",) and widgets:
                if len(widgets) >= 1: api[nid]["inputs"]["lora_name"] = widgets[0]
                if len(widgets) >= 2: api[nid]["inputs"]["strength_model"] = widgets[1]

            # заповнення widget-полів, які не підхопились
            wi = 0
            for idx, inp in enumerate(inputs_def):
                name = inp.get("name")
                if not name:
                    continue
                already_linked = name in api[nid]["inputs"] and isinstance(api[nid]["inputs"][name], list)
                already_set = name in api[nid]["inputs"] and not isinstance(api[nid]["inputs"][name], list)
                is_widget_like = ("widget" in inp) or (inp.get("type") in ("INT", "FLOAT", "STRING", "COMBO"))
                if (not already_linked) and (not already_set) and is_widget_like and wi < len(widgets):
                    api[nid]["inputs"][name] = widgets[wi]
                    wi += 1

        return api

    # ---------- Підготовка графа з промптом/сидом/префіксом ----------
    def _set_widget_value(self, ui_graph: dict, node_id: int, index: int, value: Any) -> None:
        for node in ui_graph.get("nodes", []):
            if node.get("id") == node_id:
                w = node.get("widgets_values", [])
                while len(w) <= index:
                    w.append(None)
                w[index] = value
                node["widgets_values"] = w
                break

    def create_workflow_with_realistic_prompt(self, prompt_text: str, idx: int, seed: int) -> Dict[str, Any]:
        ui_graph = json.loads(json.dumps(self.base_workflow))

        # PROMPT → CLIPTextEncode
        self._set_widget_value(ui_graph, self.prompt_node_id, 0, prompt_text)

        # SEED → RandomNoise
        self._set_widget_value(ui_graph, self.seed_node_id, 0, seed)

        # filename_prefix → SaveImage
        timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
        file_prefix = f"realistic_{timestamp_str}_{idx}"
        self._set_widget_value(ui_graph, self.save_node_id, 0, file_prefix)

        return self.ui_to_api_prompt(ui_graph)

    # ---------- Виконання та завантаження ----------
    def execute_workflow_with_wait(self, api_prompt: dict, max_wait_sec: int = 600) -> Dict[str, Any]:
        # Відправка prompt
        try:
            r = self.http.post(
                f"{self.base_url}/prompt",
                json={"prompt": api_prompt, "client_id": self.client_id},
                timeout=self.timeout,
            )
            if r.status_code >= 400:
                logger.error(f"/prompt {r.status_code} response: {r.text}")
                r.raise_for_status()
        except requests.HTTPError:
            # продублюємо тіло у випадку винятку
            try:
                logger.error(f"/prompt error body: {r.text}")
            except Exception:
                pass
            raise

        out = r.json()
        prompt_id = out.get("prompt_id")

        images_info: List[Dict[str, Any]] = []
        started = time.time()
        while time.time() - started < max_wait_sec:
            time.sleep(1)
            h = self.http.get(f"{self.base_url}/history/{prompt_id}", timeout=self.timeout)
            if h.status_code != 200:
                continue
            hist = h.json()
            if prompt_id in hist and "outputs" in hist[prompt_id]:
                outputs = hist[prompt_id]["outputs"]
                for node_id, node_out in outputs.items():
                    if "images" in node_out:
                        for im in node_out["images"]:
                            images_info.append(im)
                if images_info:
                    break

        saved_files: List[str] = []
        for im in images_info:
            filename = im["filename"]
            subfolder = im.get("subfolder", "")
            resp = self.http.get(
                f"{self.base_url}/view",
                params={"filename": filename, "subfolder": subfolder, "type": "output"},
                timeout=self.timeout,
            )
            if resp.status_code == 200:
                out_path = os.path.join(self.out_dir_images, filename)
                with open(out_path, "wb") as f:
                    f.write(resp.content)
                saved_files.append(out_path)

        return {"prompt_id": prompt_id, "saved_files": saved_files, "images_info": images_info}

    # ---------- Публічний інтерфейс ----------
    def generate_one(self, idx: int, prompt_text: str, seed: Optional[int] = None) -> Dict[str, Any]:
        if seed is None:
            seed = int.from_bytes(os.urandom(8), "big")

        # Гарантія префікса
        if not str(prompt_text).lower().startswith("s2ms8ng"):
            prompt_text = "s2ms8ng, " + prompt_text

        logger.info(f"🎯 Промпт встановлено в node {self.prompt_node_id}")
        logger.info(f"✅ Seed встановлено: {seed}")

        api_prompt = self.create_workflow_with_realistic_prompt(prompt_text, idx, seed)
        result = self.execute_workflow_with_wait(api_prompt)

        timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
        meta = {
            "timestamp": timestamp_str,
            "idx": idx,
            "seed": seed,
            "prompt_id": result.get("prompt_id"),
            "prompt": prompt_text,
            "saved_files": result.get("saved_files", []),
            "base_url": self.base_url,
        }
        meta_path = os.path.join(self.out_dir_meta, f"meta_{timestamp_str}_{idx}.json")
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)

        # .txt із промптом поруч із першим зображенням або в metadata/
        if result.get("saved_files"):
            first = result["saved_files"][0]
            base_no_ext = os.path.splitext(os.path.basename(first))[0]
            txt_path = os.path.join(self.out_dir_images, f"{base_no_ext}.txt")
        else:
            txt_path = os.path.join(self.out_dir_meta, f"{timestamp_str}_{idx}.txt")
        with open(txt_path, "w", encoding="utf-8") as tf:
            tf.write(
                f"PROMPT:\n{prompt_text}\n\nSEED: {seed}\nTIMESTAMP: {timestamp_str}\nPROMPT_ID: {result.get('prompt_id','')}\n"
            )

        return {"meta_path": meta_path, "txt_path": txt_path, **result}

    # --------- СУМІСНІСТЬ ЗІ СТАРИМ РАННЕРОМ ---------
    def generate_batch(
        self,
        count: int,
        fixed_seed: Optional[int] = None,
        prompt_builder: Optional[Callable[[], str]] = None,
    ) -> Dict[str, Any]:
        """
        Сумісний метод: старий раннер очікує .generate_batch(count).
        fixed_seed — якщо задано, однаковий сид на всі ітерації; інакше рандом кожного разу.
        prompt_builder — функція, що повертає РЯДОК промпту; за замовчуванням беремо external із Mega-генератора.
        """
        if prompt_builder is None:
            def prompt_builder():
                pair = build_realistic_prompt_pair()  # {"lore","external"}
                return pair["external"]

        success = 0
        results: List[Dict[str, Any]] = []

        logger.info(f"🚀 Початок генерації {count} реалістичних зображень")
        logger.info("🎨 Тип: звичайні дівчата з автентичними недосконалостями")

        for i in range(count):
            logger.info("============================================================")
            logger.info(f"🚀 Генерація #{i+1}/{count}")

            prompt = prompt_builder()
            if not str(prompt).lower().startswith("s2ms8ng"):
                prompt = "s2ms8ng, " + prompt

            prev = (prompt[:130] + "...") if len(prompt) > 130 else prompt
            logger.info(f"🎯 Промпт: {prev}")

            seed = fixed_seed if fixed_seed is not None else None

            try:
                res = self.generate_one(idx=i, prompt_text=prompt, seed=seed)
                results.append(res)
                if res.get("saved_files"):
                    success += 1
                    logger.info("✅ Збережено файли:")
                    for pth in res["saved_files"]:
                        logger.info(f"    • {pth}")
                else:
                    logger.warning("⚠️ Зображень не повернуто (перевір логи /history у ComfyUI).")
                if res.get("txt_path"):
                    logger.info(f"📝 Prompt TXT: {res['txt_path']}")
                if res.get("meta_path"):
                    logger.info(f"📋 Metadata JSON: {res['meta_path']}")
            except Exception as e:
                logger.error(f"❌ Помилка генерації #{i+1}: {e}")

        logger.info("============================================================")
        logger.info(f"🎉 Завершено: успішно {success}/{count}")
        logger.info(f"📁 Зображення: {self.out_dir_images}")
        logger.info(f"📁 Метадані:  {self.out_dir_meta}")

        return {"success": success, "total": count, "items": results}
