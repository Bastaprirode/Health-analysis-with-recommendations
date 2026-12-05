import os
from typing import Dict, List, Any, Optional

PROGRAMI_VEZBI: Dict[str, Dict[str, Any]] = {
    "Herniated Disc (Lumbar / Lower Back)": {
        "kljucne_reci": ["disc", "hernia", "protrusion", "extrusion", "l4", "l5", "s1", "lower back", "lumbar"],
        "opis": (
            "Program focused on unloading intervertebral discs, calming protective muscle spasms, "
            "and gradually strengthening deep core stabilizers without sudden bending or loaded twisting."
        ),
        "opsta_napomena": (
            "Perform all exercises slowly and with control. Mild muscle stretching or tension is acceptable, "
            "but sharp pain or pain radiating down the leg (peripheralization) is a signal to stop that exercise immediately."
        ),
        "izbegavati": [
            "Sudden forward bending with a rounded back (especially in the first hour after waking up)",
            "Lifting heavy objects from a bent-over posture and abrupt torso twists",
            "Full sit-ups and raising both straight legs simultaneously from a lying position"
        ],
        "crvene_zastavice": (
            "Seek urgent medical attention if you notice sudden weakness in the foot or leg (difficulty lifting toes or heel), "
            "numbness in the groin/saddle area, or loss of bowel or bladder control."
        ),
        "vezbe": [
            {
                "naziv": "90/90 Position for Lumbar Spine Decompression",
                "faza": "Acute / calming phase",
                "doziranje": "1–2 times daily for 3–5 minutes of calm diaphragmatic breathing",
                "uputstvo": (
                    "Lie on your back on a mat and rest your lower legs on a chair or sofa so your hips and knees "
                    "are bent at roughly 90°. Relax your shoulders and breathe slowly into your lower ribs."
                ),
                "ilustracija": "assets/vezbe/90_90_decompression.png"
            },
            {
                "naziv": "Supine Heel Slides",
                "faza": "Acute / calming phase",
                "doziranje": "2 sets × 8 slow repetitions per leg",
                "uputstvo": (
                    "Lie on your back with knees gently bent. Slowly slide one heel along the floor toward you within a "
                    "pain-free range without back or leg pain, then gently return to the starting position."
                ),
                "ilustracija": "assets/vezbe/heel_slides.png"
            },
            {
                "naziv": "Core Stabilization – Bird-Dog (Quadruped)",
                "faza": "Stabilization phase",
                "doziranje": "2–3 sets × 6 repetitions per side (4–5 second hold)",
                "uputstvo": (
                    "Start on all fours with hands beneath shoulders and knees beneath hips. Gently brace your core, "
                    "keep your spine neutral, and extend the opposite arm and leg to torso height without arching your lower back."
                ),
                "ilustracija": "assets/vezbe/bird_dog.png"
            }
        ]
    },
    "Spinal Canal Stenosis (Narrowing of the Spinal Canal)": {
        "kljucne_reci": ["stenosis", "canal narrowing", "spinal canal", "neurogenic claudication"],
        "opis": (
            "In lumbar spinal stenosis, symptoms typically worsen with prolonged standing and walking and ease when sitting "
            "or leaning slightly forward. Exercises focus on gentle lumbar flexion opening, hip mobility, and core stability."
        ),
        "opsta_napomena": (
            "Avoid prolonged backward arching (hyperextension) if it triggers tingling or heaviness in the legs. "
            "Take brief sitting breaks during walks as soon as calf or thigh fatigue appears."
        ),
        "izbegavati": [
            "Deep backward spine extension and prolonged static standing",
            "Sudden jumping or high-impact spinal loading"
        ],
        "crvene_zastavice": (
            "Consult a physician if your pain-free walking distance progressively shortens, "
            "or if noticeable leg weakness or balance instability develops."
        ),
        "vezbe": [
            {
                "naziv": "Single Knee-to-Chest Stretch (Supine)",
                "faza": "Decompression & mobility",
                "doziranje": "2 sets × 6 repetitions per leg (5–10 second hold)",
                "uputstvo": (
                    "Lie on your back with knees bent. Hold one knee with both hands and gently draw it toward your chest "
                    "while exhaling slowly, keeping your lower back relaxed against the floor."
                ),
                "ilustracija": "assets/vezbe/knee_to_chest.png"
            },
            {
                "naziv": "Gentle Supine Pelvic Tilt",
                "faza": "Pelvic & trunk control",
                "doziranje": "2–3 sets × 10 slow repetitions",
                "uputstvo": (
                    "Lie on your back with knees bent and feet flat on the floor. As you exhale slowly, gently flatten your lower back "
                    "toward the mat by lightly engaging your lower abdominals, hold 3 seconds, and release."
                ),
                "ilustracija": "assets/vezbe/pelvic_tilt.png"
            },
            {
                "naziv": "Glute Bridge",
                "faza": "Gluteal & hip strengthening",
                "doziranje": "2–3 sets × 8–10 repetitions",
                "uputstvo": (
                    "From a hook-lying position with knees bent, squeeze your glutes and lift your hips only to a straight torso-thigh line "
                    "(avoid over-arching the lower back), hold 2 seconds, and lower slowly."
                ),
                "ilustracija": "assets/vezbe/glute_bridge.png"
            }
        ]
    },
    "Sciatica (Sciatic Nerve Irritation)": {
        "kljucne_reci": ["sciatica", "sciatic", "nerve", "down the leg", "piriformis"],
        "opis": (
            "Program designed to calm irritation along the sciatic nerve (pain, tingling, or burning from the glute down the leg) "
            "through lumbar unloading, deep hip muscle relaxation, and controlled activation."
        ),
        "opsta_napomena": (
            "Do not force aggressive straight-leg hamstring stretches in the acute phase, as strong nerve tension "
            "can flare inflammation and pain the next day."
        ),
        "izbegavati": [
            "Forced toe-touches with straight knees",
            "Prolonged sitting on hard surfaces without standing breaks every 30–40 minutes"
        ],
        "crvene_zastavice": (
            "Seek immediate medical evaluation if foot drop, sudden leg weakness, or groin numbness occurs."
        ),
        "vezbe": [
            {
                "naziv": "90/90 Calf-Supported Position",
                "faza": "Pain calming",
                "doziranje": "Twice daily for 4–5 minutes",
                "uputstvo": (
                    "Rest your calves on a chair at a 90° angle at the hips and knees. Relax your glutes and lower back "
                    "while breathing slowly and deeply."
                ),
                "ilustracija": "assets/vezbe/90_90_decompression.png"
            },
            {
                "naziv": "Gentle Knee-to-Chest Pull",
                "faza": "Unloading",
                "doziranje": "2 sets × 6 repetitions per leg",
                "uputstvo": (
                    "Slowly draw one knee toward your chest to a point of comfortable relief without jerking or increasing "
                    "radiating pain down the leg."
                ),
                "ilustracija": "assets/vezbe/knee_to_chest.png"
            },
            {
                "naziv": "Gentle Pelvic Tilt",
                "faza": "Light activation",
                "doziranje": "2 sets × 10 repetitions",
                "uputstvo": (
                    "Lying on your back with knees bent, gently press your lower back toward the mat on an exhale and relax on an inhale."
                ),
                "ilustracija": "assets/vezbe/pelvic_tilt.png"
            }
        ]
    },
    "Cervical Spine (Neck Stiffness & Tension)": {
        "kljucne_reci": ["neck", "cervical", "shoulder", "arm tingling", "upper back"],
        "opis": (
            "Exercises to relieve neck and shoulder girdle tension, improve head posture during computer work, "
            "and strengthen deep cervical flexors."
        ),
        "opsta_napomena": (
            "All neck movements must be slow, small in range, and free of backward head circles."
        ),
        "izbegavati": [
            "Rapid head rolling and abrupt backward neck snapping",
            "Prolonged forward head posture over a phone or laptop"
        ],
        "crvene_zastavice": (
            "See a physician if dizziness, numbness/weakness in the hands or arms, or severe post-injury pain develops."
        ),
        "vezbe": [
            {
                "naziv": "Seated Chin Tuck",
                "faza": "Postural correction & unloading",
                "doziranje": "3 sets × 8 repetitions (3–4 second hold)",
                "uputstvo": (
                    "Sit upright looking straight ahead and gently glide your head and chin horizontally backward "
                    "(creating a subtle double chin) without tilting your chin down toward your chest."
                ),
                "ilustracija": "assets/vezbe/chin_tuck.png"
            }
        ]
    },
    "Hips, Knees & General Joint Mobility": {
        "kljucne_reci": ["hip", "knee", "joint", "arthritis", "stiffness", "osteoarthritis"],
        "opis": (
            "Low-impact program to preserve range of motion in the hips and knees and strengthen joint-supporting muscles."
        ),
        "opsta_napomena": (
            "Exercise within a range of motion that does not provoke sharp joint pain or swelling the following day."
        ),
        "izbegavati": [
            "Deep loaded squats and abrupt pivoting movements",
            "Exercising through sharp pain or over an acutely swollen joint"
        ],
        "crvene_zastavice": (
            "If a joint becomes suddenly swollen, red, warm, or locked, consult a physician before exercising."
        ),
        "vezbe": [
            {
                "naziv": "Glute Bridge",
                "faza": "Hip & hamstring strengthening",
                "doziranje": "3 sets × 10 repetitions",
                "uputstvo": (
                    "Lie on your back with knees bent and feet hip-width apart. Lift your hips by engaging your glutes "
                    "and lower them smoothly to the mat."
                ),
                "ilustracija": "assets/vezbe/glute_bridge.png"
            },
            {
                "naziv": "Supine Heel Slides",
                "faza": "Knee & hip mobility",
                "doziranje": "2 sets × 10 repetitions per leg",
                "uputstvo": (
                    "Smoothly bend and straighten one knee by sliding your heel along the floor without sudden movements."
                ),
                "ilustracija": "assets/vezbe/heel_slides.png"
            }
        ]
    }
}


def predlozi_program_po_simptomima(tekst_simptoma: str) -> str:
    kljucevi = list(PROGRAMI_VEZBI.keys())
    if not tekst_simptoma:
        return kljucevi[0]
    t_low = tekst_simptoma.lower()
    for naziv, podaci in PROGRAMI_VEZBI.items():
        if any(kw in t_low for kw in podaci.get("kljucne_reci", [])):
            return naziv
    return kljucevi[0]


def dohvati_program_vezbi(naziv_programa: str) -> Optional[Dict[str, Any]]:
    return PROGRAMI_VEZBI.get(naziv_programa)
