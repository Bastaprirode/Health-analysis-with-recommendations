from typing import Dict, Any

# Detailed interpretations of individual LIS laboratory parameters:
# Each entry contains:
#   - sta_je: brief description of the parameter's role
#   - nisko: what it means when below the reference range (L)
#   - visoko: what it means when above the reference range (H)
#   - uzroci: possible causes of deviation
#   - resavanje: practical steps, nutrition, follow-up, and medical consultation

TUMACENJA_PARAMETARA: Dict[str, Dict[str, str]] = {
    "White Blood Cells (WBC)": {
        "sta_je": "Total count of white blood cells responsible for the body's immune defense.",
        "nisko": "Lower values may indicate reduced immune response, recovery after a viral infection, or systemic exhaustion.",
        "visoko": "Elevated values most commonly accompany acute or chronic inflammation, infection, stress, or heightened immune activity.",
        "uzroci": "Viral or bacterial infections, inflammatory processes, physical or psychological stress, lack of sleep, or certain medications.",
        "resavanje": "Repeat a complete blood count (CBC) with differential and CRP; ensure rest, hydration, and balanced nutrition, and review results with a physician."
    },
    "Neutrophils %": {
        "sta_je": "Percentage of neutrophils — immune cells that respond first to bacterial infections and acute inflammation.",
        "nisko": "A lower percentage is more often seen in viral infections or with a relative increase in lymphocytes.",
        "visoko": "A higher percentage often accompanies bacterial infections, acute inflammatory processes, or physiological stress.",
        "uzroci": "Bacterial inflammation, tissue injury, heightened stress, or relative shifts among leukocyte subsets.",
        "resavanje": "Evaluate alongside the absolute neutrophil count (Neutrophils #), total WBC, and CRP with medical guidance."
    },
    "Lymphocytes %": {
        "sta_je": "Percentage of lymphocytes — immune cells essential for adaptive and antiviral immunity.",
        "nisko": "A lower percentage often occurs when neutrophils rise relatively due to acute inflammation or stress.",
        "visoko": "A higher percentage is more commonly seen during viral infections or the recovery phase.",
        "uzroci": "Viral infections, post-infectious recovery, chronic irritation, or reactive immune shifts.",
        "resavanje": "Compare with Lymphocytes # and overall clinical status; prioritize sleep, micronutrients, and immune-supportive nutrition."
    },
    "Monocytes %": {
        "sta_je": "Percentage of monocytes — immune cells that clear cellular debris and support tissue immune defense.",
        "nisko": "Slightly lower values usually carry no clinical significance if other CBC parameters are normal.",
        "visoko": "An elevated percentage can appear during recovery from acute infection, chronic inflammation, or tissue repair.",
        "uzroci": "Post-infection recovery, prolonged inflammatory processes, or reactive immune response.",
        "resavanje": "Monitor in a follow-up CBC alongside symptoms and other white blood cell parameters."
    },
    "Eosinophils %": {
        "sta_je": "Percentage of eosinophils — white blood cells associated with allergic reactions and parasitic responses.",
        "nisko": "Low values are common and rarely represent an isolated issue.",
        "visoko": "An elevated percentage may suggest allergic tendencies, food/substance hypersensitivity, or mucosal irritation.",
        "uzroci": "Allergies (pollen, dust, foods), atopic conditions, or reactions to medications/supplements.",
        "resavanje": "Pay attention to potential environmental or dietary allergens and consult an allergist or primary care physician."
    },
    "Basophils %": {
        "sta_je": "Percentage of basophils — the least abundant leukocyte fraction involved in allergic and inflammatory mediators.",
        "nisko": "Very low or borderline-low values are common and typically without clinical significance.",
        "visoko": "An elevated percentage may occur in allergic or chronic inflammatory conditions.",
        "uzroci": "Allergic reactions, inflammatory responses, or reactive hematologic shifts.",
        "resavanje": "Interpret only within the broader context of the full CBC and symptoms with a doctor."
    },
    "Neutrophils #": {
        "sta_je": "Absolute neutrophil count per unit volume of blood — a more precise indicator than the percentage.",
        "nisko": "A reduced absolute count may indicate lower neutrophil reserves or a viral/post-infectious drop.",
        "visoko": "An elevated absolute count reflects a true increase in neutrophils, often due to infection or inflammation.",
        "uzroci": "Infections, inflammatory conditions, intense physical exertion, or acute stress.",
        "resavanje": "Consult a physician to evaluate the underlying cause and any necessary follow-up testing."
    },
    "Lymphocytes #": {
        "sta_je": "Absolute number of lymphocytes in the blood.",
        "nisko": "A lower absolute count may accompany acute stress or certain infections.",
        "visoko": "A higher absolute count often accompanies viral infections or active immune responses.",
        "uzroci": "Viral infections, recovery phase, or immune stimulation.",
        "resavanje": "Monitor on follow-up testing alongside overall clinical condition."
    },
    "Monocytes #": {
        "sta_je": "Absolute number of monocytes in the blood.",
        "nisko": "Rarely has standalone clinical significance when the rest of the CBC is normal.",
        "visoko": "An elevated absolute count may accompany recovery after infection or chronic tissue irritation.",
        "uzroci": "Recovery following inflammation, chronic irritation, or reactive response.",
        "resavanje": "Monitor alongside other white blood cell parameters and clinical symptoms."
    },
    "Eosinophils #": {
        "sta_je": "Absolute number of eosinophils in the blood.",
        "nisko": "Low values generally require no intervention.",
        "visoko": "An elevated absolute count points toward an allergic reaction or hypersensitivity.",
        "uzroci": "Allergies, hypersensitivity, or airway/skin irritation.",
        "resavanje": "Track potential allergens and consult a physician."
    },
    "Basophils #": {
        "sta_je": "Absolute number of basophils in the blood.",
        "nisko": "Low values are normal.",
        "visoko": "Elevated values may accompany allergic or inflammatory processes.",
        "uzroci": "Allergic or inflammatory reactions.",
        "resavanje": "Evaluate together with the full CBC and symptoms."
    },
    "Red Blood Cells (RBC)": {
        "sta_je": "Red blood cells that carry oxygen from the lungs to all body tissues.",
        "nisko": "A reduced RBC count may indicate anemia, blood loss, increased red cell breakdown, or hemodilution.",
        "visoko": "An elevated count may accompany dehydration, low fluid intake, smoking, high altitude, or increased production.",
        "uzroci": "Iron or vitamin deficiency, dehydration, expanded plasma volume, or chronic cardiopulmonary load.",
        "resavanje": "Check hemoglobin, hematocrit, and iron status; adjust fluid intake and nutrient-dense nutrition with medical advice."
    },
    "Hemoglobin": {
        "sta_je": "The primary protein in red blood cells responsible for transporting oxygen throughout the body.",
        "nisko": "Low hemoglobin reduces oxygen-carrying capacity — often causing fatigue, weakness, pallor, dizziness, and shortness of breath.",
        "visoko": "Elevated hemoglobin may result from dehydration or hemoconcentration due to inadequate water intake.",
        "uzroci": "Iron deficiency, inadequate nutrient intake, blood loss, increased physiological demand, or dehydration.",
        "resavanje": "Include iron-rich foods (lean red meat, legumes, dark leafy greens) paired with vitamin C, separate tea/coffee from meals by 1–2 hours, and follow up with a doctor."
    },
    "Hematocrit": {
        "sta_je": "The proportion of total blood volume occupied by red blood cells.",
        "nisko": "Lower hematocrit accompanies anemia or blood dilution (higher fluid volume).",
        "visoko": "Higher hematocrit often indicates dehydration or thicker, more concentrated blood.",
        "uzroci": "Insufficient fluid intake, low iron/RBC count, or physical exhaustion.",
        "resavanje": "Maintain steady hydration throughout the day and review alongside hemoglobin and RBCs with a physician."
    },
    "MCV": {
        "sta_je": "Mean Corpuscular Volume — average size of a single red blood cell, helpful in classifying anemia.",
        "nisko": "Microcytosis (smaller red cells) is most commonly seen in iron deficiency.",
        "visoko": "Macrocytosis (larger red cells) may occur with vitamin B12 or folate deficiency, or liver strain.",
        "uzroci": "Iron status, B-vitamin levels, diet, or liver workload.",
        "resavanje": "Interpret alongside hemoglobin, MCH, MCHC, and iron studies with medical guidance."
    },
    "MCH": {
        "sta_je": "Mean Corpuscular Hemoglobin — average amount of hemoglobin per red blood cell.",
        "nisko": "Lower values often accompany iron deficiency and reduced hemoglobin synthesis.",
        "visoko": "Higher values may accompany larger red blood cells (elevated MCV).",
        "uzroci": "Iron deficiency or nutritional imbalance.",
        "resavanje": "Optimize nutrition and check iron status in consultation with a doctor."
    },
    "MCHC": {
        "sta_je": "Mean Corpuscular Hemoglobin Concentration — average concentration of hemoglobin within red cells.",
        "nisko": "Low MCHC (hypochromia) indicates reduced hemoglobin saturation in red cells, commonly seen in iron deficiency.",
        "visoko": "Elevated MCHC is less common and warrants verification or specific clinical evaluation.",
        "uzroci": "Iron deficiency or impaired hemoglobin synthesis.",
        "resavanje": "Compare with MCV, MCH, and serum iron with medical advice."
    },
    "Platelets": {
        "sta_je": "Blood cell fragments essential for stopping bleeding and normal blood clotting.",
        "nisko": "Low platelets may increase susceptibility to bruising or prolonged bleeding.",
        "visoko": "Elevated platelets often occur reactively during inflammation, infection, or iron deficiency.",
        "uzroci": "Reactive response to inflammation/infection, iron deficiency, medications, or marrow production shifts.",
        "resavanje": "Repeat the test and consult a doctor, especially if bruising, gum bleeding, or anticoagulant therapy is present."
    },
    "MPV": {
        "sta_je": "Mean Platelet Volume — reflects the average size, age, and reactivity of platelets.",
        "nisko": "Lower values may indicate smaller, older platelets.",
        "visoko": "Higher values often reflect younger, larger, more active platelets during increased turnover.",
        "uzroci": "Increased platelet turnover, inflammatory response, or normal CBC variation.",
        "resavanje": "Evaluate alongside total platelet count and clinical findings."
    },
    "Glucose": {
        "sta_je": "Blood sugar level — the body's primary source of cellular energy.",
        "nisko": "Low glucose (hypoglycemia) can cause weakness, shakiness, sweating, hunger, dizziness, or confusion.",
        "visoko": "Elevated glucose indicates impaired sugar regulation, insulin resistance, acute stress, or insufficient fasting before blood draw.",
        "uzroci": "Skipped meals, prolonged fasting, intense exercise, diabetes medication, or high intake of simple sugars, insulin resistance, and stress.",
        "resavanje": "For low levels, eat regular balanced meals; for elevated levels, reduce refined sugars and white flour, increase fiber and post-meal walking, and check fasting glucose/HbA1c with a doctor."
    },
    "Urea": {
        "sta_je": "Nitrogenous waste product of protein breakdown excreted by the kidneys.",
        "nisko": "Lower urea may result from lower protein intake, high fluid intake, or liver workload.",
        "visoko": "Higher urea may indicate reduced kidney filtration, dehydration, high protein intake, or catabolism.",
        "uzroci": "Dehydration, high-protein diet, kidney function, or heavy physical exertion.",
        "resavanje": "Check creatinine and urinalysis, maintain proper hydration, and align protein and fluid intake with medical advice."
    },
    "Creatinine": {
        "sta_je": "Breakdown product of muscle creatine filtered by the kidneys — a key marker of kidney function.",
        "nisko": "Lower creatinine is often seen with lower muscle mass, lower meat intake, or higher fluid volume.",
        "visoko": "Elevated creatinine may indicate reduced kidney filtration, dehydration, or high muscle mass/exertion.",
        "uzroci": "Kidney function, dehydration, higher muscle mass, or medications affecting renal clearance.",
        "resavanje": "Evaluate together with urea, electrolytes, and urinalysis with a physician or nephrologist."
    },
    "Uric Acid": {
        "sta_je": "End product of purine metabolism excreted primarily via the kidneys.",
        "nisko": "Lower values are rarely clinically concerning and often reflect diet or increased excretion.",
        "visoko": "Elevated uric acid (hyperuricemia) increases the risk of crystal deposition in joints (gout) and the urinary tract.",
        "uzroci": "Purine-rich foods (organ meats, red meat, sardines, processed meats), alcohol, fructose-sweetened drinks, low water intake, or reduced excretion.",
        "resavanje": "Limit purines, alcohol, and sugary drinks, drink plenty of water throughout the day, and monitor levels with a physician."
    },
    "Total Bilirubin": {
        "sta_je": "Bile pigment formed from hemoglobin breakdown — reflects bile metabolism and liver function.",
        "nisko": "Low values have no adverse clinical significance.",
        "visoko": "Elevated bilirubin may indicate bile stasis, liver workload, increased red cell breakdown, or benign variations (such as Gilbert's syndrome).",
        "uzroci": "Liver and biliary function, prolonged fasting, increased hemolysis, or physical stress.",
        "resavanje": "Check AST, ALT, LDH, and direct bilirubin and consult a physician."
    },
    "Total Protein": {
        "sta_je": "Total concentration of serum proteins (primarily albumin and globulins).",
        "nisko": "Reduced total protein may suggest inadequate protein intake, poor absorption, protein loss, or liver/kidney workload.",
        "visoko": "Elevated total protein is often seen with dehydration or increased immunoglobulin production during inflammation.",
        "uzroci": "Hydration status, dietary protein intake, digestion/absorption, liver/kidney function, or inflammatory processes.",
        "resavanje": "Compare with albumin and urinalysis (urine protein) with medical advice."
    },
    "Albumin": {
        "sta_je": "Main plasma protein maintaining oncotic pressure and transporting nutrients and hormones.",
        "nisko": "Low albumin may accompany poor nutritional status, liver workload, inflammation, or protein loss.",
        "visoko": "Elevated albumin is most commonly caused by dehydration (hemoconcentration).",
        "uzroci": "Hydration, nutritional intake, liver synthesis, or inflammatory states.",
        "resavanje": "Ensure quality dietary protein sources and consult a physician."
    },
    "Sodium": {
        "sta_je": "Primary extracellular electrolyte regulating fluid balance, blood pressure, and nerve-muscle signaling.",
        "nisko": "Low sodium (hyponatremia) can cause nausea, headache, weakness, drowsiness, or muscle cramps.",
        "visoko": "Elevated sodium (hypernatremia) most commonly points to water loss / dehydration or excessive salt intake.",
        "uzroci": "Water and salt balance, heavy sweating, vomiting/diarrhea, diuretics, or other medications.",
        "resavanje": "Balance water and sodium intake; consult a doctor before making abrupt fluid or electrolyte changes."
    },
    "Potassium": {
        "sta_je": "Key intracellular electrolyte essential for heart rhythm, nerve conduction, and muscle contraction.",
        "nisko": "Low potassium (hypokalemia) can cause muscle weakness, cramps, fatigue, or irregular heartbeat.",
        "visoko": "Elevated potassium (hyperkalemia) can affect cardiac rhythm and neuromuscular conduction.",
        "uzroci": "Diet, diuretics/medications, fluid loss, or kidney function.",
        "resavanje": "Any potassium correction or supplementation must be guided strictly by a physician with electrolyte monitoring."
    },
    "Chloride": {
        "sta_je": "Electrolyte working alongside sodium and bicarbonate to maintain acid-base and fluid balance.",
        "nisko": "Low chloride may accompany electrolyte loss or acid-base shifts.",
        "visoko": "Elevated chloride often accompanies dehydration or higher salt intake.",
        "uzroci": "Hydration, salt intake, fluid loss, or acid-base balance.",
        "resavanje": "Interpret together with sodium and potassium with medical consultation."
    },
    "Iron": {
        "sta_je": "Serum iron — an essential mineral required for hemoglobin synthesis and cellular respiration.",
        "nisko": "Low serum iron commonly accompanies anemia, fatigue, weakness, poor concentration, and pallor.",
        "visoko": "Elevated iron may occur with excessive supplementation, liver cell stress, or iron metabolism disorders.",
        "uzroci": "Dietary/supplemental iron intake, intestinal absorption, blood loss, or liver workload.",
        "resavanje": "Always interpret alongside CBC (hemoglobin, MCV, RBCs); do not take iron supplements without medical guidance."
    },
    "AST": {
        "sta_je": "Aspartate aminotransferase — an enzyme found predominantly in the liver as well as skeletal and heart muscle.",
        "nisko": "Low values have no negative clinical significance.",
        "visoko": "Elevated AST may indicate liver cell irritation/workload, or strenuous muscle exercise/muscle strain.",
        "uzroci": "Liver workload (fatty liver, alcohol, medications/supplements), heavy workouts, or inflammatory processes.",
        "resavanje": "Compare with ALT and LDH, reduce liver workload (fried/fatty foods, alcohol), and consult a physician."
    },
    "ALT": {
        "sta_je": "Alanine aminotransferase — an enzyme more specific to liver cells.",
        "nisko": "Low values are not a cause for concern.",
        "visoko": "Elevated ALT most commonly indicates liver cell workload or irritation.",
        "uzroci": "Hepatic steatosis (fatty liver), high sugar/fat diet, alcohol, medications, or herbal supplements.",
        "resavanje": "Improve diet and body weight gradually, avoid alcohol and unnecessary hepatotoxic substances, and follow up with a doctor."
    },
    "LDH": {
        "sta_je": "Lactate dehydrogenase — an enzyme present in many tissues released during cellular stress or turnover.",
        "nisko": "Low values generally carry no clinical significance.",
        "visoko": "Elevated LDH may accompany cellular stress, inflammation, tissue workload, strenuous exercise, or sample hemolysis.",
        "uzroci": "Tissue stress/inflammation, physical exertion, liver or blood shifts, or blood draw hemolysis.",
        "resavanje": "Interpret together with AST, ALT, CRP, and CBC with medical advice."
    },
    "CRP": {
        "sta_je": "C-reactive protein — a sensitive marker of acute or chronic inflammation in the body.",
        "nisko": "Low values (< 6.0 mg/L) indicate the absence of significant systemic inflammatory activity.",
        "visoko": "Elevated CRP indicates an active inflammatory process, infection, or tissue irritation.",
        "uzroci": "Infections, inflammatory conditions, injuries, or chronic inflammatory issues.",
        "resavanje": "Identify the underlying source of inflammation with a physician and recheck on follow-up."
    },
    "Urine pH": {
        "sta_je": "Acidity or alkalinity of the urine.",
        "nisko": "More acidic urine may favor the formation of certain crystals (such as uric acid or oxalate) if hydration is low.",
        "visoko": "More alkaline urine can occur with certain diets, delayed sample processing, or specific urinary infections.",
        "uzroci": "Dietary composition (high meat/grains vs. vegetables/fruits), hydration, or urinary tract factors.",
        "resavanje": "Maintain steady water intake and a vegetable-rich balanced diet alongside full urinalysis review."
    },
    "Urine Specific Gravity": {
        "sta_je": "Reflects the concentration of dissolved solutes in urine and the kidneys' concentrating ability.",
        "nisko": "Lower specific gravity often accompanies higher fluid intake or dilute urine.",
        "visoko": "Higher specific gravity most commonly indicates more concentrated urine due to lower water intake or dehydration.",
        "uzroci": "Daily fluid intake, sweating, water loss, or kidney concentrating function.",
        "resavanje": "Monitor daily water intake and evaluate alongside kidney biochemistry (urea, creatinine)."
    },
    "Urine Protein": {
        "sta_je": "Presence of protein in urine (normally negligible or negative).",
        "nisko": "Low / negative values represent a normal finding.",
        "visoko": "Protein in urine (proteinuria) may indicate urinary tract irritation, fever/heavy exertion, or kidney workload.",
        "uzroci": "Renal filtration, urinary tract infection, intense physical exercise, elevated blood pressure, or pregnancy.",
        "resavanje": "Repeat urinalysis and consult a physician for further evaluation."
    },
    "Urobilinogen": {
        "sta_je": "Byproduct of bilirubin breakdown in the intestines partially excreted in urine.",
        "nisko": "Low values are normal.",
        "visoko": "Elevated urobilinogen may accompany increased liver workload or increased red blood cell breakdown.",
        "uzroci": "Liver and biliary function or bilirubin metabolism.",
        "resavanje": "Compare with total bilirubin, AST, and ALT with medical advice."
    },
    "Urine Bilirubin": {
        "sta_je": "Presence of conjugated bilirubin in urine (normally negative / within normal limits).",
        "nisko": "Normal finding.",
        "visoko": "Bilirubin in urine may indicate bile flow obstruction or liver workload.",
        "uzroci": "Biliary tract or liver function.",
        "resavanje": "Requires medical evaluation and checking serum liver enzymes and bilirubin."
    },
    "Urine Ascorbic Acid": {
        "sta_je": "Presence of vitamin C in the urine.",
        "nisko": "Low values are common.",
        "visoko": "Elevated urinary vitamin C usually reflects vitamin C supplementation or citrus-rich diet and may interfere with some dipstick tests.",
        "uzroci": "Vitamin C supplements or high dietary intake.",
        "resavanje": "Note any vitamin C supplement use when interpreting urinalysis results."
    },
    "Sediment Erythrocytes": {
        "sta_je": "Number of red blood cells observed in microscopic urine sediment examination.",
        "nisko": "Normal finding.",
        "visoko": "Increased red blood cells in urine (hematuria) may indicate urinary tract irritation, gravel/stones, infection, or sample contamination.",
        "uzroci": "Urinary infections, kidney/bladder crystals or stones, mechanical irritation, or menstrual contamination.",
        "resavanje": "Repeat test with proper midstream collection (outside menstruation if applicable) and consult a doctor."
    },
    "Sediment Leukocytes": {
        "sta_je": "Number of white blood cells in urine sediment — an indicator of urinary tract inflammatory response.",
        "nisko": "Normal finding.",
        "visoko": "Increased white blood cells in urine (pyuria) commonly accompanies a urinary tract infection or mucosal irritation.",
        "uzroci": "Urinary tract infection, bladder/urethral irritation, or sample contamination.",
        "resavanje": "Maintain good hydration, consider a urine culture, and consult a physician."
    },
    "Squamous Epithelial Cells": {
        "sta_je": "Flat epithelial cells originating from external mucosal/skin surfaces in urine sediment.",
        "nisko": "Normal finding.",
        "visoko": "A higher number of these cells most commonly indicates superficial sample contamination during collection.",
        "uzroci": "Inadequate cleansing or failure to collect a midstream urine sample.",
        "resavanje": "For the next urinalysis, wash the genital area first and collect a midstream sample in a sterile container."
    },
    "Mucus": {
        "sta_je": "Presence of mucus threads in urine sediment.",
        "nisko": "Normal finding.",
        "visoko": "Increased mucus may accompany mild urinary mucosal irritation or sample contamination.",
        "uzroci": "Mucosal irritation, low fluid intake, or sample contamination.",
        "resavanje": "Increase water intake and evaluate alongside urinary leukocytes and bacteria."
    },
    "Bacteria": {
        "sta_je": "Presence of bacteria in microscopic urine sediment examination.",
        "nisko": "Normal finding.",
        "visoko": "Increased bacteria may indicate a urinary tract infection or sample contamination.",
        "uzroci": "Urinary tract infection or external contamination of the urine container.",
        "resavanje": "Consult a physician regarding a urine culture and sensitivity test alongside good hydration."
    },
    "Calcium Oxalate Crystals": {
        "sta_je": "Microscopic calcium oxalate crystals in urine sediment.",
        "nisko": "Normal finding.",
        "visoko": "Crystal presence may be associated with concentrated urine, low fluid intake, or high-oxalate foods.",
        "uzroci": "Low fluid intake, concentrated urine, or oxalate-rich foods (e.g., spinach, beets, nuts, chocolate).",
        "resavanje": "Drink plenty of water throughout the day, moderate high-oxalate foods, and follow up with a physician."
    }
}


def dohvati_detaljno_tumacenje(parametar: str) -> Dict[str, Any]:
    return TUMACENJA_PARAMETARA.get(parametar, {
        "sta_je": "Laboratory parameter included in your report.",
        "nisko": "Value below reference range — evaluate in relation to clinical findings and related parameters.",
        "visoko": "Value above reference range — evaluate in relation to clinical findings and related parameters.",
        "uzroci": "Multiple physiological, nutritional, or health factors may influence this value.",
        "resavanje": "Consult a physician or clinical biochemist for accurate interpretation and next steps."
    })
