# Conformal Coverage Under Distribution Shift

Course project investigating how split-conformal prediction behaves under two kinds of distribution shift on CIFAR-10: image corruptions (CIFAR-10-C) and label shift.

We compare a standard CIFAR-style ResNet-18 against an AugMix-trained ResNet-18 across three conformal scores (**LAC**, **APS**, and **RAPS** at target coverage $1 - \alpha = 0.90$), and then evaluate several shift-aware recovery baselines (class-conditional thresholds, label-weighted conformal with BBSE, covariate weighting, and oracle recalibration).

## Setup

Python 3.12+ with the packages in `requirements.txt`:

```bash
pip install -r requirements.txt
```

Install the PyTorch / torchvision build appropriate for your CPU or GPU.

## Running the notebooks

The repository includes the trained model weights, cached predictions for all 20 model/condition pairs, fixed split indices, and saved result CSVs, so you don't need a GPU or raw CIFAR-10-C downloads to reproduce the analysis:

- **Quickest check:** run `notebooks/05_final_analysis.ipynb` to regenerate the summary tables and plots from `results/`.
- **Recompute conformal & shift experiments (CPU):** run `03_conformal_methods.ipynb`, `04_label_shift_experiments.ipynb`, `06_shift_aware_baselines.ipynb`, and `07_robustness_checks.ipynb` directly from `cached_outputs/`.
- **Presentation figures:** `08_presentation_figures.ipynb` generates the worked examples and final slides figures (runs inference on the 10k test set using the saved checkpoints; takes ~1 min on GPU).
- **Retraining / recaching (GPU):** `00_environment_and_data.ipynb`, `01_train_models_*_colab.ipynb`, and `02_cache_model_outputs_colab.ipynb` require the full CIFAR-10 / CIFAR-10-C datasets.

See [`notebooks/README.md`](notebooks/README.md) for the full list of notebooks.

## Repo structure

```text
├── notebooks/        # End-to-end experiment notebooks (00 to 08)
├── src/              # Shared ResNet-18, vectorized conformal helpers, corruption functions
├── data/             # CIFAR-10 test_batch and fixed 5k/5k split indices (seeds 42-44)
├── checkpoints/      # Trained Standard and AugMix ResNet-18 weights
├── cached_outputs/   # Cached logits and softmax probabilities (clean + 9 corruptions)
├── results/          # Saved metric tables and summary CSVs
└── figures/          # Exported PNG and PDF figures
```

## Experimental setup

- **Models:** CIFAR-style ResNet-18 (3×3 conv stem, no maxpool), trained for 75 epochs with SGD + cosine schedule, either standard augmentation or AugMix (width 3, severity 3, $\alpha=1.0$, JSD weight 12).
- **Conformal methods ($\alpha = 0.10$):**
  - **LAC:** $s(x, y) = 1 - p_y(x)$
  - **APS:** randomized cumulative softmax mass up to the rank of $y$
  - **RAPS:** APS + $\lambda \max(\text{rank}(y) - k_{\text{reg}}, 0)$ with $\lambda = 0.02, k_{\text{reg}} = 1$
- **Calibration:** 5,000 clean test images for calibration, 5,000 for evaluation, using the finite-sample quantile $k = \lceil (n+1)(1-\alpha) \rceil = 4501$. Thresholds stay frozen under shift unless explicitly evaluating a shift-aware baseline.
- **Shifts:**
  - *Image corruption:* Gaussian noise, defocus blur, and brightness at severities 1, 3, and 5 (CIFAR-10-C).
  - *Label shift:* all 45 unordered pairs of emphasized CIFAR-10 classes at mild (0.30), moderate (0.40), and severe (0.60) pair mass, plus balanced (136 target priors total).

## Main takeaways

- **Clean data:** Standard and AugMix reach ~95.1% and ~95.3% top-1 accuracy, and all conformal methods hit ~90% marginal coverage.
- **Image corruption:** Coverage drops sharply under Gaussian noise (down to ~0.49 on average at severity 5) and defocus blur (~0.72 at severity 5), while brightness is mild (~0.87). AugMix retains noticeably higher coverage than Standard under noise and blur. Coverage drops because the models stay overconfident even when accuracy collapses (e.g., Standard at noise 5: 26.5% accuracy vs. 85.0% mean confidence).
- **Label shift:** Averaging over all 45 pairs cancels out by symmetry, hiding large per-pair swings (at severe shift, LAC pair means range from ~0.85 to ~0.93).
- **Recovery:**
  - *Label shift* can be fixed without target labels: class-conditional (Mondrian) thresholds and BBSE label-weighted conformal both bring all 45 pair means back near 0.90 with minimal set-size overhead.
  - *Corruption* is much harder without labels: covariate weighting breaks down under severe noise because clean/corrupted logits barely overlap (effective sample size ~17/5000). Labeled recalibration restores 0.90 coverage, but set size is dictated by the underlying model (~7.3 labels for Standard vs. ~2.5 for AugMix under noise 5).

![Coverage across all 45 label-shift class pairs](figures/figure6_label_shift_rotation_coverage.png)

## References

- Angelopoulos & Bates (2023), *A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification*
- Angelopoulos et al. (ICLR 2021), *Uncertainty Sets for Image Classifiers Using Conformal Prediction* (RAPS)
- Romano, Sesia & Candès (NeurIPS 2020), *Classification with Valid and Adaptive Coverage* (APS)
- Sadinle, Lei & Wasserman (JASA 2019), *Least Ambiguous Set-Valued Classifiers with Bounded Error Levels* (LAC)
- Hendrycks & Dietterich (ICLR 2019), *Benchmarking Neural Network Robustness to Common Corruptions and Perturbations* (CIFAR-10-C)
- Hendrycks et al. (ICLR 2020), *AugMix: A Simple Data Processing Method to Improve Robustness and Uncertainty*
- Tibshirani et al. (NeurIPS 2019), *Conformal Prediction Under Covariate Shift*
- Podkopaev & Ramdas (UAI 2021), *Distribution-Free Uncertainty Quantification for Classification Under Label Shift*
- Lipton, Wang & Smola (ICML 2018), *Detecting and Correcting for Label Shift with Black Box Predictors* (BBSE)
- Vovk (ACML 2012), *Conditional Validity of Inductive Conformal Predictors*
- Kasa & Taylor (2023), *Empirically Validating Conformal Prediction on Modern Vision Architectures Under Distribution Shift and Long-tailed Data*
- Si et al. (ICLR 2024), *PAC Prediction Sets Under Label Shift*
- Guille-Escuret et al. (NeurIPS 2024), *Expecting the Unexpected: Towards Broad Out-of-Distribution Detection*
