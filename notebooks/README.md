# Notebook guide

These notebooks implement the workflow from data preparation through the final analysis. Saved outputs are included for inspection.

| Notebook | Stage | Purpose | Saved run output |
|---|---:|---|---|
| `00_environment_and_data.ipynb` | 1 | Runtime, CIFAR-10 loading, and saved disjoint splits | Yes |
| `01_train_models_local_validation.ipynb` | 2 support | Local forward/backward, smoke, overfit, and timing checks only | Yes; not the official training run |
| `01_train_models_standard_colab.ipynb` | 2 | Official 75-epoch standard ResNet-18 training | Yes; completion at epoch 75 |
| `01_train_models_augmix_colab.ipynb` | 3 | Official 75-epoch AugMix ResNet-18 training | Yes; completion at epoch 75 |
| `02_cache_model_outputs_colab.ipynb` | 4 | One-pass cache generation and audit for 20 model-condition pairs | Yes; audit passed 20/20 |
| `03_conformal_methods.ipynb` | 5–7 | LAC, APS, and RAPS calibration and corruption evaluation | Yes; includes the APS clean-coverage flag and its independent audit |
| `04_label_shift_experiments.ipynb` | 8 | Class-conditional metrics and all 45 emphasized class-pair rotations | Yes; baseline audit, 136 priors, full rotation, and illustrative contrasts |
| `05_final_analysis.ipynb` | 9 | Final tables and figures from saved CSVs | Yes; saved summaries, figures, and source checks |
| `06_shift_aware_baselines.ipynb` | 10 | Class-conditional, label-weighted, covariate-weighted and recalibrated baselines on 100 splits | Yes; includes the exact-reproduction audit of Stages 5-8 |
| `07_robustness_checks.ipynb` | 11 | 100 splits, bootstrap intervals, alpha, lambda, confidence, temperature scaling | Yes |
| `08_presentation_figures.ipynb` | 12 | Worked examples and final-presentation figures | Yes; includes the CIFAR-10-C regeneration audit |

Stages 5–7 are combined in one executed notebook because the methods share the same cached probabilities, saved splits, and corruption conditions. Corruption evaluation is included there; it does not add another model or shift type.

## Running the notebooks

- The GitHub repository includes the complete Stage 4 prediction cache bundle, the three fixed split-index files, the CIFAR-10 test batch used for label checks, and the APS/RAPS randomization values. Start with Stage 5 in `03_conformal_methods.ipynb` to recompute the clean and corruption metrics, then run Stage 8 in `04_label_shift_experiments.ipynb`. These analyses reuse the saved predictions and run without GPU inference or CIFAR-10-C downloads.
- Stage 4 checks that all 20 prediction files are present and validates them in cache-only mode. If a cache is missing, it generates the missing predictions and needs the approved CIFAR-10-C arrays and fixed model checkpoints. A CUDA Colab runtime is recommended for cache generation.
- `00_environment_and_data.ipynb` uses an existing local CIFAR-10 copy or ZIP; it does not download the raw dataset. It creates the fixed split-index files in `data/splits/`. The complete CIFAR-10 dataset and input ZIPs are not stored in Git; the repository tracks only the CIFAR-10 `test_batch` needed for label checks and the three small split files.
- Official model training requires the local CIFAR-10 training data and a CUDA runtime. `02_cache_model_outputs_colab.ipynb` downloads and extracts the approved CIFAR-10-C arrays only if they are missing. Keep source datasets and downloaded archives outside Git.
- Stage 9 reads the saved Stage 4–8 CSVs and compact metadata in `results/`. It recreates the split partition rule in memory and does not require datasets, saved split files, model weights, or prediction caches. With the default `REGENERATE_FIGURES=False`, it displays newly calculated plots while retaining existing PNG/PDF files; set the option to `True` to replace the saved exports.
- The full-rotation section in Stage 8 can run on its own from the saved class-conditional metrics, baseline audit, and illustrative-result CSVs. It performs CPU reweighting for all 45 pairs and reproduces the existing example rows. Stage 9 includes the full pair-distribution figure and keeps the two detailed contrasts as examples.

The local pre-training notebook is supporting evidence. It does not count toward either official 75-epoch run.

## Additional analyses and presentation figures

- `06_shift_aware_baselines.ipynb` compares class-conditional, label-weighted, covariate-weighted, and recalibrated baselines using cached predictions. Its opening audit checks compatibility with the Stage 5-8 results.
- `07_robustness_checks.ipynb` adds 100 splits, bootstrap intervals, and sensitivity analyses using the same caches on CPU.
- `08_presentation_figures.ipynb` generates the final plots and worked examples. It also loads the saved model checkpoints and runs inference to audit regenerated corruption images. Its saved figures are already available under `figures/`.

The original three-split analysis describes sensitivity to overlapping partitions. The expanded analyses use 100 splits and bootstrap intervals; these do not include training randomness because there is one trained network per recipe. Frozen-threshold results and the shift-aware baselines have different information requirements, as specified in Notebook 06.

## Methods and references

Score definitions and numerical checks are given in `03_conformal_methods.ipynb`; the additional correction methods are described in `06_shift_aware_baselines.ipynb`. The [proposal](../revised_conformal_proposal.pdf) and [final report](../final_report.pdf) provide the study design and interpretation.

| Role in this project | Reference | Reference implementation or data |
|---|---|---|
| Split conformal prediction and LAC background | [1. Angelopoulos and Bates (2023), *A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification*](https://arxiv.org/abs/2107.07511) | [Author tutorial notebooks](https://github.com/aangelopoulos/conformal-prediction) |
| RAPS | [2. Angelopoulos et al. (ICLR 2021), *Uncertainty Sets for Image Classifiers Using Conformal Prediction*](https://arxiv.org/abs/2009.14193) | [Author implementation](https://github.com/aangelopoulos/conformal_classification) |
| Common image corruptions | [3. Hendrycks and Dietterich (ICLR 2019), *Benchmarking Neural Network Robustness to Common Corruptions and Perturbations*](https://arxiv.org/abs/1903.12261) | [CIFAR-10-C source data](https://zenodo.org/records/2535967) |
| AugMix training | [4. Hendrycks et al. (ICLR 2020), *AugMix: A Simple Data Processing Method to Improve Robustness and Uncertainty*](https://arxiv.org/abs/1912.02781) | [Author implementation](https://github.com/google-research/augmix) |
| APS | [5. Romano, Sesia, and Candès (NeurIPS 2020), *Classification with Valid and Adaptive Coverage*](https://arxiv.org/abs/2006.02544) | [Author implementation](https://github.com/msesia/arc) |
| Conformal prediction under shift: background | [6. Tibshirani et al. (NeurIPS 2019), *Conformal Prediction Under Covariate Shift*](https://arxiv.org/abs/1904.06019) | Background for the exchangeability limitation |
| Label-shift conformal weighting (Stage 10 baseline) | [8. Podkopaev and Ramdas (UAI 2021), *Distribution-Free Uncertainty Quantification for Classification Under Label Shift*](https://arxiv.org/abs/2103.03323) | Weighting formula implemented in `src/conformal.py` |
| Class-conditional conformal (Stage 10 baseline) | [Vovk (ACML 2012), *Conditional Validity of Inductive Conformal Predictors*](https://proceedings.mlr.press/v25/vovk12.html); Sadinle, Lei and Wasserman (JASA 2019), *Least Ambiguous Set-Valued Classifiers with Bounded Error Levels* (also the LAC reference) | Implemented in `src/conformal.py` |
| Label-shift weight estimation (BBSE) | [9. Lipton, Wang and Smola (ICML 2018), *Detecting and Correcting for Label Shift with Black Box Predictors*](https://arxiv.org/abs/1802.03916) | Implemented in `src/conformal.py` |
| Related: PAC sets under label shift | [10. Si et al. (ICLR 2024), *PAC Prediction Sets Under Label Shift*](https://arxiv.org/abs/2310.12964) | Background |
| Related: conformal vision models under shift | [11. Kasa and Taylor (2023), *Empirically Validating Conformal Prediction on Modern Vision Architectures Under Distribution Shift and Long-tailed Data*](https://arxiv.org/abs/2307.01088) | Background |
| Evaluation across different shift mechanisms: motivation | [7. Guille-Escuret et al. (NeurIPS 2024), *Expecting the Unexpected: Towards Broad Out-of-Distribution Detection*](https://arxiv.org/abs/2308.11480) | Background for studying two distinct shift mechanisms |
