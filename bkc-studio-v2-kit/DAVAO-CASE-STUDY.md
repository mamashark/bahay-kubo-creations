# Davao City — first successful BKC render

Date: 2026-12-10. Title: How Davao City must feel like...

## Confirmed by operator
All eight images were initially uploaded to the media library but were not added to the generation reference box. The operator explicitly added the images to the reference box for the third render and reported success. The successful video shows the intended scenes; the user approved its visual direction. This is strong evidence for the attachment failure, not a verified backend trace or proof that no other settings changed.

| Attempt | Local output filename | Result |
|---|---|---|
| 1 | hf_20261210_001104_6f29e626-4434-4f62-b80d-494f1e7b805b.mp4 | Unwanted photorealistic reinterpretation; intended images not attached |
| 2 | hf_20261210_002608_3c0d97da-a531-4e88-8229-20b4a9d4c301.mp4 | Generic GTA-like scene, different character/buildings; intended images not attached |
| 3 | hf_20261210_003817_f9990e30-e17d-40d4-8729-be499724cecd.mp4 | Reference-box attachment corrected; successful visual direction; final post-production pending |

Recorded review: 12.25s, 1440×2560, 24fps (verify local file with ffprobe). Known remaining issue: shot 06 daylight follows sunset; some crop margins tight. Exact successful prompt, provider model/mode settings, actual chip labels, charge and request evidence: pending operator confirmation. Provider: Higgsfield (confirmed in conversation). Do not reconstruct missing values from earlier draft prompts. Archive the successful output locally, record its SHA-256, save exact prompt/settings from generation history if available, and review actual cut frames before retiming.

## Reference map
01 City Hall; 02 San Pedro Street jeepney; 03 USeP Obrero; 04 Bankerohan; 05 People's Park; 06 Kadayawan; 07 Roxas Night Market; 08 Jack's Ridge. Actual provider labels must be checked, not assumed from filenames.

Default strategy: qualified multi-reference generation first. If attachment is verified but fidelity fails, diagnose prompt/motion/mode and try an approved single-shot test before any batch. No automatic paid retries.
