# Conformal Coverage Under Distribution Shift

How reliable are conformal prediction sets when image quality or class frequencies change?

This project compares LAC, APS, and RAPS with standard and AugMix ResNet-18 classifiers on CIFAR-10 and CIFAR-10-C. It evaluates frozen clean-calibration thresholds under distribution shift, then examines published correction methods.

**[Final report](final_report.pdf) · [Presentation](final_presentation.pdf) · [Notebook guide](notebooks/README.md)**

## Experiments

- **Image corruption:** Gaussian noise, defocus blur, and brightness at severities 1, 3, and 5.
- **Label shift:** all 45 emphasized class pairs at three levels, plus a balanced baseline.
- **Recovery and robustness:** class-conditional and weighted conformal baselines, corrupted-data recalibration, 100 random splits, bootstrap intervals, and parameter sensitivity.

The target coverage is 90%. We compare coverage with prediction-set size, empty-set rate, and classification accuracy.

## Main findings

- Image corruption can reduce coverage far below its target. AugMix improves robustness in these experiments but does not preserve nominal coverage under severe corruption.
- Under label shift, the emphasized classes determine whether coverage rises or falls. Class-conditional and label-weighted baselines improve coverage in the evaluated scenarios.
- Recovering coverage can require large prediction sets, so coverage and efficiency must be assessed together.

![Coverage under image corruption](figures/final_corruption_coverage_ci.png)

*Coverage averaged across the three conformal methods. Full results and limitations are in the report.*

## Reproduce

Use Python 3.12+ and the packages in [requirements.txt](requirements.txt).

| Goal | Entry point |
|---|---|
| Baseline summaries and plots from saved metrics | [05_final_analysis.ipynb](notebooks/05_final_analysis.ipynb) |
| Shift-aware baselines and robustness checks from cached predictions (CPU) | [06_shift_aware_baselines.ipynb](notebooks/06_shift_aware_baselines.ipynb), then [07_robustness_checks.ipynb](notebooks/07_robustness_checks.ipynb) |
| Presentation figures and worked examples | [08_presentation_figures.ipynb](notebooks/08_presentation_figures.ipynb) |

Notebook 08 includes fresh model inference. Setup, training, cache generation, and figure-export options are documented in the [notebook guide](notebooks/README.md).

## Data and references

Data: [CIFAR-10](https://www.cs.toronto.edu/~kriz/cifar.html) and [CIFAR-10-C](https://zenodo.org/records/2535967).

See the [methods and references](notebooks/README.md#methods-and-references) for source papers and reference implementations, the [results guide](results/README.md) for saved tables, and [figures/](figures/) for plots.
