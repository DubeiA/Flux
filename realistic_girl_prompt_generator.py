#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Генератор реалістичних промптів для звичайних дівчат
Фокус на автентичність, недосконалості та домашню атмосферу
"""

import random
from typing import Dict, List

class RealisticGirlPromptGenerator:
    """Генератор реалістичних промптів для звичайних дівчат з акцентом на автентичність"""

    def __init__(self):
        # Типи звичайних жінок (не моделі!)
        self.woman_types = [
            "ordinary American woman",
            "regular college student", 
            "working mom",
            "young professional woman",
            "girl next door type",
            "casual everyday woman",
            "natural amateur girl",
            "real girlfriend type",
            "authentic neighborhood woman",
            "unpretentious regular girl"
        ]

        # Вік (реалістичний діапазон)
        self.ages = [
            "early twenties",
            "mid twenties", 
            "late twenties",
            "early thirties",
            "around thirty"
        ]

        # Тип тіла (реалістичний, не ідеальний)
        self.body_types = [
            "average build, not slim or idealized",
            "slightly curvy with soft belly",
            "normal proportions, not perfect",
            "everyday body type with natural curves",
            "regular build with realistic proportions",
            "soft feminine curves, not toned",
            "natural body without gym perfection",
            "comfortable with her imperfect body"
        ]

        # Обличчя та недосконалості (ключова особливість!)
        self.facial_imperfections = [
            "visible imperfections: uneven skin tone, small blemishes, asymmetrical features",
            "natural face with minor acne scars, slightly uneven eyebrows",
            "authentic skin texture with pores visible, no makeup perfection",
            "real skin with occasional breakouts, natural shine",
            "imperfect smile with slightly crooked teeth",
            "tired eyes with subtle dark circles, authentic expression",
            "natural freckles and skin texture, no filter perfection",
            "asymmetrical features that make her uniquely beautiful"
        ]

        # Зуби та посмішка
        self.teeth_types = [
            "slightly imperfect smile",
            "natural teeth, not perfectly white",
            "authentic smile with small gap between front teeth",
            "genuine laugh showing imperfect but charming teeth",
            "real smile, not dentist-perfect"
        ]

        # Волосся (несистематизоване)
        self.hair_styles = [
            "unstyled, slightly frizzy hair with strands falling forward",
            "messy bun with loose pieces framing face",
            "natural waves, not perfectly styled",
            "simple ponytail, practical not perfect",
            "bedhead hair, naturally tousled", 
            "hair pulled back casually, some flyaways",
            "natural texture, not salon-perfect",
            "everyday hairstyle, comfortable and real"
        ]

        # Домашній одяг (не гламурний!)
        self.home_clothing = [
            "simple home clothes: loose tank top and sweatpants",
            "comfortable pajama shorts and oversized t-shirt",
            "yoga pants and sports bra, post-workout casual",
            "old college sweatshirt and leggings",
            "basic cotton underwear, nothing fancy",
            "soft cotton dress, comfortable for home",
            "mismatched loungewear that feels good",
            "everyday underwear and loose robe"
        ]

        # Домашнє середовище (захаращене!)
        self.home_settings = [
            "ordinary cluttered home interior",
            "messy but lived-in bedroom",
            "small apartment with everyday chaos",
            "real home with dishes in sink visible",
            "authentic living space, not cleaned for photos",
            "cozy but imperfect domestic setting",
            "genuine home environment with personal items scattered"
        ]

        # Деталі беладу (важливо для реалізму!)
        self.clutter_details = [
            ["laundry basket half-full", "open laptop on messy table", "shoes left near sofa"],
            ["pile of books or magazines", "mug with coffee stains", "phone charging cable on floor"],
            ["unmade bed with rumpled sheets", "clothes draped over chair", "empty water glass"],
            ["makeup scattered on dresser", "hair tie on wrist", "cozy blanket in background"],
            ["mail pile on counter", "keys and wallet on side table", "snack wrapper visible"],
            ["art supplies or crafts mid-project", "cushions not perfectly arranged", "personal photos on walls"],
            ["plants that need watering", "books with bookmarks sticking out", "comfortable mess of daily life"]
        ]

        # Камера та кути (selfie-стиль!)
        self.camera_modes = [
            "front-facing selfie, full body seated pose",
            "intimate phone selfie angle, slightly awkward crop",
            "mirror selfie with phone visible in shot",
            "webcam perspective, sitting at desk",
            "casual selfie, reaching for phone camera",
            "spontaneous self-portrait, natural and unposed",
            "amateur phone photography, real not professional"
        ]

        # Композиція (не ідеальна!)
        self.composition_flaws = [
            "slightly awkward angle, cropped edges",
            "amateur framing, not perfectly centered", 
            "casual composition, focus on intimacy over perfection",
            "phone selfie quality, intimate perspective",
            "real person taking her own photo, authentic feel",
            "imperfect framing that feels genuine and personal"
        ]

        # Освітлення (природне!)
        self.lighting_types = [
            "natural daylight mixed with lamp glow, uneven shadows",
            "afternoon sunlight through window, creating soft natural light",
            "bedroom lamp creating warm intimate glow",
            "morning light filtering through curtains, gentle and real",
            "evening ambient lighting, cozy and authentic",
            "natural indoor lighting, no professional setup",
            "realistic home lighting with mixed light sources"
        ]

        # Сексуальність (сирá, не вульгарна!)
        self.natural_sexuality = [
            "natural, raw, unpolished sensuality",
            "authentic feminine energy, not performed",
            "genuine intimate moment, not staged",
            "real woman comfortable in her own skin",
            "natural confidence with authentic sexual energy",
            "unguarded sensuality, intimate and real"
        ]

        # Вираз обличчя (ключова частина!)
        self.facial_expressions = [
            "slightly open lips, as if just tasted something sweet, hint of gloss like after ice cream",
            "lower lip gently caught between teeth, playful tension",
            "natural smile with genuine warmth and slight mischief",
            "contemplative expression with soft, inviting eyes",
            "spontaneous laugh captured mid-giggle, authentic joy",
            "gentle bite of lower lip while thinking, unconscious sensuality",
            "mouth slightly parted in natural rest position, relaxed and inviting"
        ]

        # Погляд (найважливіша частина!)
        self.eye_expressions = [
            "direct gaze into camera, wide and hungry, pleading with intensity",
            "eyes looking straight at viewer with genuine connection and vulnerability", 
            "intimate eye contact, as if sharing a secret",
            "warm eyes with slight sparkle of mischief and invitation",
            "genuine gaze that feels like she's really seeing the viewer",
            "eyes that convey both innocence and knowing sensuality",
            "authentic expression of desire mixed with everyday relatability"
        ]

        # Поза тіла (природна!)
        self.body_postures = [
            "sitting casually on chair or bed edge, relaxed but intimate",
            "leaning slightly forward, shoulders relaxed, casual but inviting",
            "cross-legged on bed or couch, comfortable and natural",
            "lying on side with head propped up, intimate and relaxed",
            "sitting on floor against wall, knees drawn up casually",
            "reclining back against pillows, natural and unposed",
            "kneeling on bed or couch, playful but authentic"
        ]

        # Положення голови (важливо!)
        self.head_positions = [
            "head tilted upward, exposing neck, gaze aimed up toward lens",
            "slight head tilt to one side, natural and engaging",
            "chin slightly raised in confident but subtle pose",
            "head resting on hand, contemplative and intimate",
            "natural head position, not overly posed or artificial",
            "head turned slightly to show profile while maintaining eye contact"
        ]

        # Атмосфера інтимності
        self.intimacy_atmosphere = [
            "imperfections in body and room highlight the raw, authentic sensuality",
            "viewer feels invited into a personal, private moment",
            "sexual charge lives in her eyes, lips, and body language — not exposure",
            "intimacy created through genuine human connection, not performance",
            "atmosphere of trust and authenticity, like real girlfriend",
            "feeling of catching someone in a genuine, unguarded moment"
        ]

        # Загальна мета (що хочемо досягти)
        self.aesthetic_goals = [
            "evoke deep intimacy through flaws and realism: a regular woman in a messy home, radiating strong sexual tension through gaze and parted lips",
            "capture the eroticism of everyday life: ordinary becomes extraordinary through authentic femininity",
            "show that real women are sexier than perfect models through genuine emotion and connection",
            "create intimacy through imperfection: beauty in the real, unfiltered, and authentic",
            "demonstrate that genuine desire and connection are more powerful than physical perfection"
        ]

    def generate_realistic_scenario(self) -> str:
        """Генерує повний реалістичний сценарій як один цілісний промпт з префіксом s2ms8ng"""

        # Обов'язковий префікс
        prefix = "s2ms8ng"

        # Основні компоненти
        woman_type = random.choice(self.woman_types)
        age = random.choice(self.ages)
        body_type = random.choice(self.body_types)
        facial_imperfections = random.choice(self.facial_imperfections)
        teeth = random.choice(self.teeth_types)
        hair = random.choice(self.hair_styles)
        clothing = random.choice(self.home_clothing)
        setting = random.choice(self.home_settings)
        clutter = random.choice(self.clutter_details)
        camera = random.choice(self.camera_modes)
        composition = random.choice(self.composition_flaws)
        lighting = random.choice(self.lighting_types)
        sexuality = random.choice(self.natural_sexuality)
        facial_expr = random.choice(self.facial_expressions)
        eyes = random.choice(self.eye_expressions)
        posture = random.choice(self.body_postures)
        head_pos = random.choice(self.head_positions)
        intimacy = random.choice(self.intimacy_atmosphere)
        goal = random.choice(self.aesthetic_goals)

        # Складаємо цілісний промпт
        prompt_parts = [
            f"{prefix},",
            f"SUBJECT: {woman_type}, {age},",
            f"APPEARANCE: {body_type}, {facial_imperfections}, {teeth}, {hair},",
            f"CLOTHING: {clothing},",
            f"CAMERA: {camera}, {composition},", 
            f"LIGHTING: {lighting},",
            f"ENVIRONMENT: {setting} with details: {', '.join(clutter)},",
            f"SEXUALITY: {sexuality},",
            f"FACIAL: {facial_expr}, {eyes},",
            f"POSTURE: {posture}, {head_pos},",
            f"ATMOSPHERE: {intimacy},",
            f"AESTHETIC: realistic, candid, unpolished style that avoids filters, model-like perfection, or studio setup,",
            f"VIBE: ordinary selfie of a regular woman with unintentional erotic undertone,",
            f"GOAL: {goal}"
        ]

        return " ".join(prompt_parts)

    def generate_multiple_prompts(self, count: int = 5) -> List[str]:
        """Генерує кілька різних реалістичних промптів"""
        return [self.generate_realistic_scenario() for _ in range(count)]

if __name__ == "__main__":
    generator = RealisticGirlPromptGenerator()

    print("🎯 Генератор реалістичних промптів для звичайних дівчат")
    print("=" * 60)

    # Генеруємо кілька прикладів
    for i in range(3):
        prompt = generator.generate_realistic_scenario()
        print(f"\n📝 Приклад {i+1}:")
        print(prompt)
        print("=" * 60)
