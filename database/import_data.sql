-- ============================================================
-- AI Drug Recommendation System - Import Knowledge Base Data
-- Run this AFTER schema.sql in MySQL Workbench
-- ============================================================

USE drug_recommendation;

-- -----------------------------------------------------------
-- Drug Categories & Drugs
-- -----------------------------------------------------------
INSERT IGNORE INTO drugs (name, name_lower, category) VALUES
  ('Ibuprofen', 'ibuprofen', 'Pain Reliever'),
  ('Acetaminophen', 'acetaminophen', 'Pain Reliever'),
  ('Aspirin', 'aspirin', 'Pain Reliever'),
  ('Naproxen', 'naproxen', 'Pain Reliever'),
  ('Diclofenac', 'diclofenac', 'Pain Reliever'),
  ('Tramadol', 'tramadol', 'Pain Reliever'),
  ('Paracetamol', 'paracetamol', 'Pain Reliever'),
  ('Amoxicillin', 'amoxicillin', 'Antibiotic'),
  ('Azithromycin', 'azithromycin', 'Antibiotic'),
  ('Ciprofloxacin', 'ciprofloxacin', 'Antibiotic'),
  ('Doxycycline', 'doxycycline', 'Antibiotic'),
  ('Metronidazole', 'metronidazole', 'Antibiotic'),
  ('Penicillin', 'penicillin', 'Antibiotic'),
  ('Escitalopram', 'escitalopram', 'Antidepressant'),
  ('Sertraline', 'sertraline', 'Antidepressant'),
  ('Fluoxetine', 'fluoxetine', 'Antidepressant'),
  ('Venlafaxine', 'venlafaxine', 'Antidepressant'),
  ('Bupropion', 'bupropion', 'Antidepressant'),
  ('Duloxetine', 'duloxetine', 'Antidepressant'),
  ('Citalopram', 'citalopram', 'Antidepressant'),
  ('Paroxetine', 'paroxetine', 'Antidepressant'),
  ('Cetirizine', 'cetirizine', 'Antihistamine'),
  ('Loratadine', 'loratadine', 'Antihistamine'),
  ('Fexofenadine', 'fexofenadine', 'Antihistamine'),
  ('Diphenhydramine', 'diphenhydramine', 'Antihistamine'),
  ('Levocetirizine', 'levocetirizine', 'Antihistamine'),
  ('Metformin', 'metformin', 'Antidiabetic'),
  ('Glipizide', 'glipizide', 'Antidiabetic'),
  ('Insulin', 'insulin', 'Antidiabetic'),
  ('Liraglutide', 'liraglutide', 'Antidiabetic'),
  ('Sitagliptin', 'sitagliptin', 'Antidiabetic'),
  ('Clonazepam', 'clonazepam', 'Anti-anxiety'),
  ('Diazepam', 'diazepam', 'Anti-anxiety'),
  ('Alprazolam', 'alprazolam', 'Anti-anxiety'),
  ('Buspirone', 'buspirone', 'Anti-anxiety'),
  ('Lorazepam', 'lorazepam', 'Anti-anxiety'),
  ('Etonogestrel', 'etonogestrel', 'Birth Control'),
  ('Levonorgestrel', 'levonorgestrel', 'Birth Control'),
  ('Drospirenone', 'drospirenone', 'Birth Control'),
  ('Lisinopril', 'lisinopril', 'Blood Pressure'),
  ('Amlodipine', 'amlodipine', 'Blood Pressure'),
  ('Losartan', 'losartan', 'Blood Pressure'),
  ('Metoprolol', 'metoprolol', 'Blood Pressure'),
  ('Valsartan', 'valsartan', 'Blood Pressure'),
  ('Quetiapine', 'quetiapine', 'Antipsychotic'),
  ('Olanzapine', 'olanzapine', 'Antipsychotic'),
  ('Risperidone', 'risperidone', 'Antipsychotic'),
  ('Aripiprazole', 'aripiprazole', 'Antipsychotic');

-- -----------------------------------------------------------
-- Side Effects (drug_id references from the inserts above)
-- -----------------------------------------------------------
INSERT IGNORE INTO side_effects (drug_id, effect_name, source) VALUES
  -- Ibuprofen (id=1)
  ((SELECT id FROM drugs WHERE name_lower='ibuprofen'), 'Stomach upset', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='ibuprofen'), 'Heartburn', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='ibuprofen'), 'Drowsiness', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='ibuprofen'), 'Nausea', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='ibuprofen'), 'Dizziness', 'knowledge_base'),
  -- Acetaminophen (id=2)
  ((SELECT id FROM drugs WHERE name_lower='acetaminophen'), 'Nausea', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='acetaminophen'), 'Stomach pain', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='acetaminophen'), 'Loss of appetite', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='acetaminophen'), 'Headache', 'knowledge_base'),
  -- Aspirin (id=3)
  ((SELECT id FROM drugs WHERE name_lower='aspirin'), 'Heartburn', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='aspirin'), 'Stomach upset', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='aspirin'), 'Nausea', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='aspirin'), 'Bleeding risk', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='aspirin'), 'Ringing in ears', 'knowledge_base'),
  -- Cetirizine (id=22)
  ((SELECT id FROM drugs WHERE name_lower='cetirizine'), 'Drowsiness', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='cetirizine'), 'Dry mouth', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='cetirizine'), 'Fatigue', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='cetirizine'), 'Headache', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='cetirizine'), 'Dizziness', 'knowledge_base'),
  -- Loratadine (id=23)
  ((SELECT id FROM drugs WHERE name_lower='loratadine'), 'Headache', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='loratadine'), 'Dry mouth', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='loratadine'), 'Fatigue', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='loratadine'), 'Drowsiness (mild)', 'knowledge_base'),
  -- Escitalopram (id=14)
  ((SELECT id FROM drugs WHERE name_lower='escitalopram'), 'Nausea', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='escitalopram'), 'Insomnia', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='escitalopram'), 'Fatigue', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='escitalopram'), 'Drowsiness', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='escitalopram'), 'Weight changes', 'knowledge_base'),
  -- Sertraline (id=15)
  ((SELECT id FROM drugs WHERE name_lower='sertraline'), 'Nausea', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='sertraline'), 'Diarrhea', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='sertraline'), 'Insomnia', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='sertraline'), 'Dizziness', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='sertraline'), 'Fatigue', 'knowledge_base'),
  -- Metformin (id=27)
  ((SELECT id FROM drugs WHERE name_lower='metformin'), 'Nausea', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='metformin'), 'Diarrhea', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='metformin'), 'Stomach upset', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='metformin'), 'Metallic taste', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='metformin'), 'Vitamin B12 deficiency', 'knowledge_base'),
  -- Amoxicillin (id=8)
  ((SELECT id FROM drugs WHERE name_lower='amoxicillin'), 'Nausea', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='amoxicillin'), 'Diarrhea', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='amoxicillin'), 'Rash', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='amoxicillin'), 'Vaginal yeast infection', 'knowledge_base'),
  -- Clonazepam (id=32)
  ((SELECT id FROM drugs WHERE name_lower='clonazepam'), 'Drowsiness', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='clonazepam'), 'Dizziness', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='clonazepam'), 'Fatigue', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='clonazepam'), 'Memory problems', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='clonazepam'), 'Dependency risk', 'knowledge_base'),
  -- Lisinopril (id=40)
  ((SELECT id FROM drugs WHERE name_lower='lisinopril'), 'Dry cough', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='lisinopril'), 'Dizziness', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='lisinopril'), 'Headache', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='lisinopril'), 'Hyperkalemia', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='lisinopril'), 'Fatigue', 'knowledge_base'),
  -- Quetiapine (id=45)
  ((SELECT id FROM drugs WHERE name_lower='quetiapine'), 'Drowsiness', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='quetiapine'), 'Dizziness', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='quetiapine'), 'Weight gain', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='quetiapine'), 'Dry mouth', 'knowledge_base'),
  ((SELECT id FROM drugs WHERE name_lower='quetiapine'), 'Constipation', 'knowledge_base');

-- -----------------------------------------------------------
-- Alternatives
-- -----------------------------------------------------------
INSERT IGNORE INTO alternatives (drug_id, alternative_name, confidence)
SELECT d.id, a.drug_name, 95.0
FROM (
  SELECT 'ibuprofen' AS src, 'naproxen' AS drug_name
  UNION ALL SELECT 'ibuprofen', 'diclofenac'
  UNION ALL SELECT 'ibuprofen', 'acetaminophen'
  UNION ALL SELECT 'ibuprofen', 'aspirin'
  UNION ALL SELECT 'acetaminophen', 'ibuprofen'
  UNION ALL SELECT 'acetaminophen', 'naproxen'
  UNION ALL SELECT 'acetaminophen', 'aspirin'
  UNION ALL SELECT 'aspirin', 'ibuprofen'
  UNION ALL SELECT 'aspirin', 'acetaminophen'
  UNION ALL SELECT 'aspirin', 'naproxen'
  UNION ALL SELECT 'cetirizine', 'loratadine'
  UNION ALL SELECT 'cetirizine', 'fexofenadine'
  UNION ALL SELECT 'cetirizine', 'levocetirizine'
  UNION ALL SELECT 'loratadine', 'cetirizine'
  UNION ALL SELECT 'loratadine', 'fexofenadine'
  UNION ALL SELECT 'loratadine', 'levocetirizine'
  UNION ALL SELECT 'escitalopram', 'sertraline'
  UNION ALL SELECT 'escitalopram', 'fluoxetine'
  UNION ALL SELECT 'escitalopram', 'citalopram'
  UNION ALL SELECT 'sertraline', 'escitalopram'
  UNION ALL SELECT 'sertraline', 'fluoxetine'
  UNION ALL SELECT 'amoxicillin', 'azithromycin'
  UNION ALL SELECT 'amoxicillin', 'doxycycline'
  UNION ALL SELECT 'azithromycin', 'amoxicillin'
  UNION ALL SELECT 'azithromycin', 'doxycycline'
  UNION ALL SELECT 'metformin', 'glipizide'
  UNION ALL SELECT 'metformin', 'sitagliptin'
  UNION ALL SELECT 'clonazepam', 'diazepam'
  UNION ALL SELECT 'clonazepam', 'alprazolam'
  UNION ALL SELECT 'clonazepam', 'lorazepam'
  UNION ALL SELECT 'clonazepam', 'buspirone'
  UNION ALL SELECT 'lisinopril', 'losartan'
  UNION ALL SELECT 'lisinopril', 'valsartan'
  UNION ALL SELECT 'lisinopril', 'amlodipine'
  UNION ALL SELECT 'amlodipine', 'lisinopril'
  UNION ALL SELECT 'amlodipine', 'losartan'
  UNION ALL SELECT 'quetiapine', 'olanzapine'
  UNION ALL SELECT 'quetiapine', 'risperidone'
  UNION ALL SELECT 'quetiapine', 'aripiprazole'
  UNION ALL SELECT 'naproxen', 'ibuprofen'
  UNION ALL SELECT 'naproxen', 'diclofenac'
  UNION ALL SELECT 'naproxen', 'acetaminophen'
  UNION ALL SELECT 'diclofenac', 'ibuprofen'
  UNION ALL SELECT 'diclofenac', 'naproxen'
  UNION ALL SELECT 'diclofenac', 'acetaminophen'
) a
JOIN drugs d ON d.name_lower = a.src;

-- -----------------------------------------------------------
-- Interactions
-- -----------------------------------------------------------
INSERT IGNORE INTO interactions (drug_a, drug_b, risk, effect) VALUES
  ('warfarin', 'aspirin', 'High', 'Increased bleeding risk. Avoid combination.'),
  ('warfarin', 'ibuprofen', 'High', 'Increased bleeding risk. Use alternative pain reliever.'),
  ('warfarin', 'naproxen', 'High', 'Increased bleeding risk. Monitor INR closely.'),
  ('aspirin', 'ibuprofen', 'Moderate', 'Increased stomach bleeding risk. Use with caution.'),
  ('aspirin', 'naproxen', 'Moderate', 'Increased stomach bleeding risk.'),
  ('lisinopril', 'spironolactone', 'High', 'Dangerously high potassium levels. Avoid if possible.'),
  ('lisinopril', 'potassium', 'Moderate', 'May increase potassium levels. Monitor.'),
  ('metformin', 'insulin', 'Moderate', 'Increased hypoglycemia risk. Monitor blood sugar.'),
  ('metformin', 'contrast dye', 'Moderate', 'Risk of lactic acidosis. Temporarily stop metformin.'),
  ('alcohol', 'metronidazole', 'High', 'Severe nausea, vomiting, headache. Avoid alcohol.'),
  ('alcohol', 'ibuprofen', 'Moderate', 'Increased stomach bleeding risk.'),
  ('alcohol', 'acetaminophen', 'High', 'Increased liver toxicity risk.'),
  ('alcohol', 'diazepam', 'High', 'Severe sedation, respiratory depression.'),
  ('alcohol', 'clonazepam', 'High', 'Severe sedation, respiratory depression. Avoid.'),
  ('alcohol', 'tramadol', 'High', 'Increased sedation, seizure risk.'),
  ('cetirizine', 'alcohol', 'Moderate', 'Increased drowsiness. Avoid driving.'),
  ('diphenhydramine', 'alcohol', 'High', 'Severe drowsiness, impaired coordination.'),
  ('sertraline', 'ibuprofen', 'Moderate', 'Increased bleeding risk.'),
  ('escitalopram', 'ibuprofen', 'Moderate', 'Increased bleeding risk.'),
  ('fluoxetine', 'tramadol', 'High', 'Serotonin syndrome risk. Avoid combination.'),
  ('sertraline', 'tramadol', 'High', 'Serotonin syndrome risk. Avoid combination.'),
  ('bupropion', 'tramadol', 'Moderate', 'Increased seizure risk.'),
  ('ciprofloxacin', 'dairy', 'Moderate', 'Reduced antibiotic absorption. Avoid dairy within 2 hours.'),
  ('doxycycline', 'dairy', 'Moderate', 'Reduced absorption. Avoid dairy within 2 hours.'),
  ('metoprolol', 'ibuprofen', 'Moderate', 'May reduce blood pressure control.'),
  ('lisinopril', 'ibuprofen', 'Moderate', 'Reduced blood pressure control, kidney risk.'),
  ('amlodipine', 'grapefruit', 'Moderate', 'Increased drug level. Avoid grapefruit.'),
  ('simvastatin', 'grapefruit', 'High', 'Increased muscle damage risk. Avoid grapefruit.'),
  ('phentermine', 'bupropion', 'Moderate', 'Increased heart rate and blood pressure.');
