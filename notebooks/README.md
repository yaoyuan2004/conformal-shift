# Notebooks

Run order and what each notebook does:

| Notebook | Description | Needs GPU? |
|---|---|---|
| `00_environment_and_data.ipynb` | Load local CIFAR-10 and create the three 5k/5k test splits (seeds 42–44) | No |
| `01_train_models_local_validation.ipynb` | Quick local sanity checks (shapes, 128-image overfit, 1-epoch timing) | No |
| `01_train_models_standard_colab.ipynb` | Train standard ResNet-18 for 75 epochs on Colab | Yes |
| `01_train_models_augmix_colab.ipynb` | Train AugMix ResNet-18 for 75 epochs on Colab | Yes |
| `02_cache_model_outputs_colab.ipynb` | Cache logits/probabilities on clean CIFAR-10 and CIFAR-10-C | Yes (if regenerating) |
| `03_conformal_methods.ipynb` | LAC, APS, and RAPS calibration and corruption evaluation | No |
| `04_label_shift_experiments.ipynb` | Class-conditional metrics and all 45 class-pair label-shift rotations | No |
| `05_final_analysis.ipynb` | Summary tables and main figures from saved CSVs | No |
| `06_shift_aware_baselines.ipynb` | Mondrian, label-weighted (BBSE), covariate-weighted, and recalibrated baselines | No |
| `07_robustness_checks.ipynb` | 100 splits, bootstrap CIs, $\alpha$/$\lambda$ sweeps, overconfidence, temperature scaling | No |
| `08_presentation_figures.ipynb` | Worked examples and presentation figures | Optional (~1 min on GPU) |

## Notes

- Notebooks `03`–`07` run directly from the committed caches in `cached_outputs/` and CSVs in `results/` — no raw CIFAR-10-C download or model inference needed.
- Training notebooks (`01_*_colab.ipynb`) have `RUN_OFFICIAL_TRAINING = False` by default so accidental reruns don't overwrite checkpoints.
- `05_final_analysis.ipynb` has `REGENERATE_FIGURES = False` by default; flip it to `True` if you want to overwrite the saved PNG/PDF files.
