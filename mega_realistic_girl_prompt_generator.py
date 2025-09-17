# mega_realistic_girl_prompt_generator.py
# -*- coding: utf-8 -*-
"""
ELITE AI IMAGE PROMPT SPECIALIST v2.2 (WAN 2.2 14B ready) — FEMALE ONLY

Видає пару промптів:
(A) "lore"  — внутрішній опис (НЕ відправляти в модель)
(B) "external" — наддетальний промпт (йде в ComfyUI / далі у WAN)

Гарантії:
- external ЗАВЖДИ починається з "s2ms8ng, "
- ТІЛЬКИ ЖІНКИ: словники без чоловічих ролей + фінальна санітизація тексту
- Реалізм, недосконалості, натяк через позу/жест/текстуру (без оголенки)
"""

import random
import re
from typing import List, Dict

ADULT_AGES = [
    "late twenties", "early thirties", "mid thirties", "late thirties",
    "early forties", "mid forties", "late forties", "fifty years old"
]

# Чорний список термінів (підстраховка)
_MALE_BLOCK = [
    r"\bman\b", r"\bmale\b", r"\bboy\b", r"\bhusband\b", r"\bboyfriend\b",
    r"\bmen\b", r"\bmales\b", r"\bboys\b", r"\bgentleman\b", r"\bfather\b",
    r"\buncle\b", r"\bbrother\b"
]
_MALE_RE = re.compile("|".join(_MALE_BLOCK), flags=re.IGNORECASE)

def _female_only(text: str) -> str:
    """Забирає будь-які male-згадки, якщо раптом прослизнули, і нормалізує під female контекст."""
    # Найпростіше — прибрати слово, бо заміна на "woman" у контексті родинних слів не завжди коректна
    cleaned = _MALE_RE.sub(" ", text)
    # Прибрати подвійні пробіли
    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip()
    return cleaned

class MegaEroticPromptGenerator:
    def __init__(self, seed: int | None = None):
        if seed is not None:
            random.seed(seed)
        self.prefix = "s2ms8ng"

        # Persona — FEMALE ONLY
        self.genders = ["female"]  # жодних інших
        self.body_types = ["slim", "average", "curvy", "overweight", "softly muscular"]
        self.professions = [
            # тільки жіночі/нейтральні професії
            "bank employee", "nurse", "school teacher", "cleaner",
            "office clerk", "IT support specialist", "call center operator",
            "accountant", "shop assistant", "librarian", "receptionist",
            "cashier", "barista"
        ]
        self.statuses = ["single", "divorced", "married", "widowed", "separated"]
        self.story_contexts = [
            "evening after work", "Sunday afternoon alone",
            "late night before sleep", "early morning before leaving for work",
            "day off at home with chores"
        ]
        self.psych_details = [
            "loneliness", "quiet craving for attention", "vulnerability",
            "soft self-confidence", "nostalgic calm", "subtle insecurity with warmth",
            "tired tenderness", "hunger for closeness"
        ]
        self.sexual_energy = [
            "suggestion, not exposure",
            "tension through posture and gaze",
            "intimacy via gesture and fabric tension",
            "quiet heat in lips and eyes",
            "charged stillness, implicit desire"
        ]

        # Imperfections
        self.imperfections = [
            "fine wrinkles", "light under-eye circles", "visible pores",
            "slightly messy hair", "asymmetrical smile",
            "tiny skin blemishes", "uneven skin tone",
            "soft cellulite texture on thighs", "natural body folds"
        ]

        # Environment
        self.times = ["morning", "afternoon", "evening", "night"]
        self.locations = ["bedroom", "kitchen", "living room", "office corner"]
        self.clutter = [
            "laundry basket", "coffee mug", "scattered bills",
            "charging cables", "TV remote", "unmade bed",
            "open wardrobe door", "paper stacks", "crumbs on table",
            "half-empty water bottle", "hairbrush with strands", "slippers near bed"
        ]
        self.lighting = [
            "uneven lamp glow + weak daylight",
            "warm bedside lamp with blue TV spill",
            "phone flash and dim room light",
            "soft kitchen lamp with shadows",
            "window light partially blocked by curtains"
        ]
        self.props = [
            "glasses", "phone", "cheap earbuds", "notebook", "water bottle",
            "bill receipts", "throw blanket", "hair tie on wrist", "remote on sofa",
            "lip balm", "loose sweater on chair back"
        ]

        # Camera & composition
        self.devices = ["cheap phone", "front selfie camera", "webcam"]
        self.angles = ["front", "low", "high", "three-quarter"]
        self.framings = ["full body", "half body", "waist-up", "tight crop"]
        self.compositions = [
            "slightly tilted", "uncentered framing", "edge cuts",
            "minor motion blur", "imperfect selfie crop", "subtle lens smear"
        ]
        self.lens_artifacts = [
            "micro glare", "finger smudge", "faint chromatic aberration", "sensor noise in shadows"
        ]

        # Expression / gesture
        self.faces = ["faint smile", "tired softness", "subtle smirk", "calm focus", "shy glow"]
        self.mouths = ["parted glossy lips", "light lip bite", "slightly open lips", "moist lips"]
        self.gazes = ["into lens", "slightly above lens", "sideways", "down to the phone"]
        self.postures = [
            "seated on the bed edge", "leaning forward slightly",
            "standing with relaxed shoulders", "sitting on a chair, back slightly curved",
            "half-lying against cushions"
        ]
        self.gestures = [
            "hand near waistline", "touching hair", "fingers near lips",
            "one hand on thigh", "adjusting shirt hem", "loosely crossing arms then relaxing"
        ]

        # Look & clothing
        self.hair = [
            "messy bun", "loose ponytail", "slightly tangled hair",
            "hair tucked behind one ear", "short bob slightly disheveled"
        ]
        self.clothing = [
            "loose cotton shirt and sweatpants", "soft home T-shirt and leggings",
            "oversized hoodie with shorts", "thin tank top and pajama pants",
            "simple blouse with jeans", "old comfy sweater and yoga pants",
            "house dress with cardigan"
        ]
        self.fabric_tension = [
            "fabric stretching naturally over chest", "soft pull at waistline",
            "subtle tension at hips", "gentle fold at stomach",
            "relaxed neckline with collarbone shadow"
        ]

        # Extra cues (відео-план)
        self.micro_motion = [
            "barely perceptible breath lift in chest",
            "gentle head sway as if stabilizing",
            "faint hair movement from turning slightly",
            "micro tremble in phone hand suggested by blur"
        ]
        self.ambient_audio = [
            "distant TV hum", "quiet fridge buzz", "street noise through window",
            "soft clock tick", "neighbor muffled music"
        ]

    # -------- PUBLIC API --------
    def generate_pair(self) -> Dict[str, str]:
        gender = "female"
        age = random.choice(ADULT_AGES)
        body = random.choice(self.body_types)
        job = random.choice(self.professions)
        status = random.choice(self.statuses)
        story_context = random.choice(self.story_contexts)

        imps = self._pick(self.imperfections, random.choice([3,4]))
        psych = random.choice(self.psych_details)
        sex_energy = random.choice(self.sexual_energy)

        time_of_day = random.choice(self.times)
        environment = random.choice(self.locations)
        dom_clutter = self._pick(self.clutter, random.choice([2,3]))
        light = random.choice(self.lighting)
        prop = self._pick(self.props, random.choice([2,3]))

        device = random.choice(self.devices)
        angle = random.choice(self.angles)
        framing = random.choice(self.framings)
        composition = self._pick(self.compositions, random.choice([2,3]))
        artifacts = self._pick(self.lens_artifacts, 1)

        facial = random.choice(self.faces)
        mouth = random.choice(self.mouths)
        gaze = random.choice(self.gazes)
        posture = random.choice(self.postures)
        gesture = random.choice(self.gestures)

        hair = random.choice(self.hair)
        clothing = random.choice(self.clothing)
        sex_vector = self._pick(self.fabric_tension, 1)[0]

        micro_motion = random.choice(self.micro_motion)
        ambience = random.choice(self.ambient_audio)

        # (A) INTERNAL LORE
        lore = (
            "CHARACTER LORE BUILDER\n"
            f"Subject: {age} {gender}, {body}\n"
            f"Profession: {job}\n"
            f"Status: {status}\n"
            f"Context: {story_context} at {time_of_day}\n"
            f"Home: {', '.join(dom_clutter)}, {', '.join(prop)}, {light}\n"
            f"Imperfections: {', '.join(imps)}\n"
            f"Psychological Detail: {psych}\n"
            f"Sexual Energy: {sex_energy}\n"
            f"Ambient: {ambience}\n"
            f"Micro-motion cue (for video planning): {micro_motion}"
        )
        lore = _female_only(lore)

        # (B) EXTERNAL
        external_core = (
            f"{framing} candid {angle} shot of an {age}, {body}, {status} {job}, captured on {device}. "
            f"Scene: {environment} at {time_of_day}, with {', '.join(dom_clutter)} and {', '.join(prop)}. "
            f"Lighting: {light}, imperfect, uneven, phone-like. "
            f"Composition: {', '.join(composition)}, raw realism, {artifacts[0]}. "
            f"Appearance: {', '.join(imps)}, {hair}, {clothing}. "
            f"Pose: {posture}, {gesture}. "
            f"Expression: {facial}, {mouth}, gaze {gaze}. "
            f"Texture & Fabric: {sex_vector}. "
            f"Mood: intimacy through imperfection, suggestion not exposure."
        )
        external_core = _female_only(external_core)

        external = f"{self.prefix}, {external_core}"
        if not external.lower().startswith("s2ms8ng"):
            external = "s2ms8ng, " + external  # дубль-гарантія

        return {"lore": external.replace(self.prefix + ", ", "") and lore, "external": external}

    def generate_multiple_pairs(self, n: int) -> List[Dict[str, str]]:
        return [self.generate_pair() for _ in range(max(1, n))]

    # -------- utils --------
    @staticmethod
    def _pick(pool: List[str], k: int) -> List[str]:
        k = max(1, min(k, len(pool)))
        return random.sample(pool, k)
