"""
CycleSync Knowledge Base
Seed documents for the RAG vector store covering cycle phases,
nutrition by dietary preference, workout guidance, and hydration.
"""

CYCLE_PHASE_DOCS = [
    # ── Menstrual phase (Days 1-5) ──
    """PHASE: Menstrual (Days 1-5)
    Hormones: Estrogen and progesterone are at their lowest levels.
    Energy: Generally low energy, fatigue is common. The body is shedding the uterine lining.
    Symptoms: Cramps, bloating, headaches, mood swings, lower back pain.
    Iron: Iron levels drop due to blood loss — prioritize iron-rich foods.
    Exercise recommendation: Light movement is beneficial. Gentle yoga, walking, light stretching.
    Avoid high-intensity workouts. Listen to your body — rest if needed.
    Nutrition focus: Anti-inflammatory foods, iron-rich foods (spinach, lentils, red meat),
    warm comforting meals, magnesium-rich foods (dark chocolate, nuts) to ease cramps.
    Hydration: Increase water intake to offset bloating. Warm herbal teas (ginger, chamomile) help with cramps.""",

    # ── Follicular phase (Days 6-14) ──
    """PHASE: Follicular (Days 6-14)
    Hormones: Estrogen begins rising steadily. FSH stimulates follicle growth.
    Energy: Energy increases progressively. Mood improves. Creativity peaks.
    Body: Metabolism is slightly slower — you may need fewer calories.
    Exercise recommendation: Best time for high-intensity workouts. HIIT, heavy weight training,
    challenging cardio, learning new exercises. Muscle building is most effective here.
    Estrogen supports muscle recovery and strength gains.
    Nutrition focus: Light, fresh foods. Lean proteins, fermented foods (kimchi, yogurt),
    complex carbs for sustained energy. Phytoestrogens (flaxseeds, soy) support estrogen metabolism.
    Hydration: Standard hydration — 2-3 liters. Electrolyte-rich drinks post heavy workouts.""",

    # ── Ovulatory phase (Days 15-17) ──
    """PHASE: Ovulatory (Days 15-17)
    Hormones: Estrogen peaks. LH surges triggering ovulation. Testosterone briefly rises.
    Energy: Peak energy, confidence, and sociability. Highest physical performance window.
    Body: Core temperature rises slightly. Metabolism begins to speed up.
    Exercise recommendation: Peak performance phase. PR attempts, competitions, group fitness,
    high-intensity circuits, heavy compound lifts (squats, deadlifts, bench press).
    Take advantage of peak strength and endurance.
    Nutrition focus: Fiber-rich foods to support estrogen clearance (cruciferous vegetables,
    whole grains). Antioxidant-rich fruits. Lighter carbs. Zinc-rich foods (pumpkin seeds).
    Hydration: Increase slightly as core temp rises. 2.5-3.5 liters.""",

    # ── Luteal phase (Days 18-28) ──
    """PHASE: Luteal (Days 18-28)
    Hormones: Progesterone rises and dominates. Estrogen has a secondary smaller rise then both drop.
    Energy: Energy gradually decreases. PMS symptoms may appear in late luteal phase.
    Symptoms: Bloating, breast tenderness, irritability, cravings, anxiety, trouble sleeping.
    Body: Metabolism speeds up — you burn 100-300 more calories/day. Basal temp stays elevated.
    Exercise recommendation: Early luteal — moderate strength training, steady-state cardio, pilates.
    Late luteal — reduce intensity. Yoga, swimming, moderate walks. Avoid overexertion.
    The body retains more water and joints may feel looser (injury risk is higher).
    Nutrition focus: Complex carbs (sweet potato, oats, brown rice) to support serotonin production
    and curb cravings. Magnesium and B6 to ease PMS. Calcium-rich foods. Healthy fats (avocado, nuts).
    Hydration: Critical — body retains water but still needs 2.5-3+ liters.
    Reduce caffeine and sodium to minimize bloating.""",
]

NUTRITION_DOCS = [
    # ── Vegetarian protein sources ──
    """DIET: Vegetarian — Protein Sources and Meal Planning
    Daily protein target for active women: 1.2-1.6g per kg bodyweight.
    Top vegetarian protein sources per 100g:
    - Paneer/cottage cheese: 18g protein
    - Greek yogurt: 10g protein
    - Lentils (dal): 9g protein (cooked)
    - Chickpeas (chana): 8.9g protein (cooked)
    - Eggs: 13g protein
    - Tofu: 8g protein
    - Quinoa: 4.4g protein (cooked)
    - Edamame: 11g protein
    - Milk: 3.4g protein per 100ml
    - Whey protein supplement: 24g per scoop
    Sample high-protein vegetarian day (60kg woman, ~80-90g target):
    Breakfast: Greek yogurt parfait with nuts and seeds (25g protein)
    Lunch: Rajma (kidney bean curry) with brown rice + side of paneer (28g protein)
    Snack: Protein smoothie with whey, banana, peanut butter (28g protein)
    Dinner: Tofu stir-fry with quinoa and edamame (22g protein)""",

    # ── Vegan protein sources ──
    """DIET: Vegan — Protein Sources and Meal Planning
    Key challenge: Getting complete amino acid profiles without animal products.
    Strategy: Combine legumes + grains, or use complete plant proteins.
    Top vegan protein sources per 100g:
    - Tempeh: 19g protein
    - Seitan: 25g protein
    - Lentils: 9g protein (cooked)
    - Black beans: 8.9g protein (cooked)
    - Tofu (firm): 8g protein
    - Chickpeas: 8.9g protein (cooked)
    - Hemp seeds: 31g protein
    - Pumpkin seeds: 19g protein
    - Nutritional yeast: 50g protein
    - Pea protein supplement: 21g per scoop
    Critical nutrients to track: B12 (must supplement), Iron (pair with vitamin C),
    Omega-3 (algae-based DHA/EPA), Calcium, Zinc, Iodine.
    Sample high-protein vegan day (60kg woman):
    Breakfast: Overnight oats with hemp seeds, chia, soy milk (22g protein)
    Lunch: Buddha bowl — tempeh, quinoa, black beans, avocado (30g protein)
    Snack: Trail mix with pumpkin seeds + pea protein shake (25g protein)
    Dinner: Lentil pasta with nutritional yeast sauce + roasted chickpeas (26g protein)""",

    # ── Non-vegetarian protein sources ──
    """DIET: Non-Vegetarian — Protein Sources and Meal Planning
    Advantage: Complete proteins are readily available in most meals.
    Top non-veg protein sources per 100g:
    - Chicken breast: 31g protein
    - Turkey breast: 29g protein
    - Salmon: 25g protein (plus omega-3 fatty acids)
    - Eggs: 13g protein
    - Lean beef: 26g protein
    - Shrimp: 24g protein
    - Greek yogurt: 10g protein
    - Tuna: 30g protein
    Cycle-phase pairing:
    - Menstrual: Red meat (iron recovery), salmon (anti-inflammatory omega-3)
    - Follicular: Lean chicken/turkey, eggs, light fish
    - Ovulatory: Shrimp, lean meats, eggs — light but protein-dense
    - Luteal: Salmon (omega-3 for mood), turkey (tryptophan for serotonin), eggs
    Sample high-protein day (60kg woman):
    Breakfast: 3-egg omelette with veggies and cheese (25g protein)
    Lunch: Grilled chicken salad with quinoa (35g protein)
    Snack: Greek yogurt + protein bar (22g protein)
    Dinner: Baked salmon with sweet potato and greens (30g protein)""",
]

WORKOUT_DOCS = [
    """WORKOUT GUIDE: Menstrual Phase Exercises
    Goal: Gentle movement to ease cramps and improve blood flow. No PRs this week.
    Recommended:
    - Gentle yoga flow (20-30 min): Cat-cow, child's pose, supine twist, legs up the wall
    - Walking (20-40 min): Low-intensity, outdoor if possible for vitamin D
    - Light stretching: Hip openers, hamstring stretches, lower back release
    - Foam rolling: Focus on lower back and legs
    - Light swimming: Easy laps, water walking
    Avoid: Heavy deadlifts, intense HIIT, hot yoga, inversions if uncomfortable.
    Sets/reps: If doing any resistance work, use 50-60% of normal weight, 2 sets of 12-15 reps.
    Recovery: 8+ hours sleep. Epsom salt baths for cramp relief.""",

    """WORKOUT GUIDE: Follicular Phase Exercises
    Goal: Progressive overload. Build strength and learn new movements.
    Recommended:
    - Heavy compound lifts: Squats (4x6-8), Deadlifts (4x5), Bench press (4x6-8), Rows (4x8)
    - HIIT sessions (20-30 min): Tabata, sprint intervals, battle ropes
    - Power exercises: Box jumps, kettlebell swings, clean and press
    - New skill work: Try a new class, learn Olympic lifts, attempt pistol squats
    - Cardio: Running, cycling, jump rope — push your pace
    Intensity: 70-85% of 1RM for strength work. Push hard — recovery is fast.
    Frequency: 4-5 sessions/week. Muscle protein synthesis is elevated.
    Recovery: Standard — 7-8 hours sleep, protein within 30 min post-workout.""",

    """WORKOUT GUIDE: Ovulatory Phase Exercises
    Goal: Peak performance. Competition and PRs.
    Recommended:
    - PR attempts: Test 1RM on major lifts
    - High-intensity circuits: Full-body compound movements, minimal rest
    - Group fitness: CrossFit WODs, spin classes, boot camps
    - Sports/competition: Best window for games and races
    - Explosive training: Plyometrics, sprints, agility drills
    Intensity: 85-95% effort. You can handle volume AND intensity.
    Warning: Injury risk slightly elevated due to estrogen peak affecting ligament laxity.
    Warm up thoroughly, especially knees and ankles.
    Frequency: 4-5 sessions, can handle back-to-back intense days.""",

    """WORKOUT GUIDE: Luteal Phase Exercises
    Goal: Maintain fitness, manage PMS symptoms, avoid overtraining.
    Early luteal (Days 18-23):
    - Moderate strength: 3x10-12 at 60-70% 1RM
    - Steady-state cardio: 30-40 min jog, elliptical, cycling
    - Pilates: Core stability, posture work
    - Moderate yoga: Vinyasa flow, not hot yoga
    Late luteal (Days 24-28):
    - Restorative yoga: Yin yoga, gentle stretching
    - Walking: 30 min daily
    - Light resistance bands: Upper body, glutes
    - Swimming: Easy pace, relaxing
    Avoid: Heavy lifting in late luteal, high-impact plyometrics, hot environments.
    Joint laxity increases — ACL injury risk is higher. Focus on controlled movements.
    Note: You burn 100-300 extra cal/day — don't restrict food, fuel the engine.""",
]

HYDRATION_DOCS = [
    """HYDRATION GUIDE: Water Intake by Cycle Phase
    Base recommendation: 2.7 liters/day for women (from all sources including food).
    Active women: Add 500-1000ml for exercise days.

    By phase:
    - Menstrual: 2.5-3L. Extra water helps with bloating (counterintuitive but true).
      Add: Ginger tea, warm lemon water, chamomile tea.
    - Follicular: 2-2.5L standard. Increase on heavy workout days.
      Add: Green tea for antioxidants, coconut water post-workout.
    - Ovulatory: 2.5-3.5L. Core temp rises, you sweat more.
      Add: Electrolyte drinks during intense sessions. Cucumber/mint water.
    - Luteal: 2.5-3L+. Body retains water but still needs intake.
      Add: Dandelion tea (natural mild diuretic), reduce caffeine.
      Reduce: Sodium to minimize water retention.

    Dehydration signs: Dark urine, headache, fatigue, dizziness, dry lips.
    Overhydration signs: Clear urine constantly, nausea, bloating.
    Goal: Pale yellow urine throughout the day.

    Timing tips:
    - 500ml upon waking
    - 250ml 30 min before meals
    - 500ml during workout (sip every 15 min)
    - 250ml before bed (not too much — sleep disruption)

    Supplements to consider:
    - Electrolyte packets on heavy workout days (sodium, potassium, magnesium)
    - Magnesium glycinate before bed (helps sleep + cramps)""",
]

ALL_DOCUMENTS = CYCLE_PHASE_DOCS + NUTRITION_DOCS + WORKOUT_DOCS + HYDRATION_DOCS