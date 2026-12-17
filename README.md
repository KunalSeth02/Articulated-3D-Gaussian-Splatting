# Deformation-adaptive covariance correction for articulated 3D Gaussian splatting

**Kunal Seth** · IIIT Bangalore · AID 836, 3D Computer Vision · Problem 2

[Open in Colab](https://colab.research.google.com/github/KunalSeth02/Articulated-3D-Gaussian-Splatting/blob/main/Kunal_3D_computer_Vision_project.ipynb) · [View the executed notebook](Kunal_3D_computer_Vision_project.ipynb) · [Read the five-page report](ArmStudy.pdf) · [Browse the results table](summary.csv)

When a robot arm bends, linear blend skinning (LBS) can shrink the Gaussians near its elbow. This experiment keeps the centre trajectories the same across smooth skinning methods and changes how each Gaussian's shape responds to contraction. Across eight unseen motions, the strongest adaptive setting reduced mean elbow surface error by **29.72%** relative to LBS at a density threshold of 0.5.

![A two-link arm moving under LBS, partial correction and rotation-only transport](Motion.gif)

The preview shows LBS, a fixed exponent of 0.5 and rotation-only covariance, from left to right. It uses a separate motion from the eight evaluation poses. The adaptive variants are evaluated with the 3D metrics below.

## Reproduce the results in Colab

1. Download [Inputs.zip](https://github.com/KunalSeth02/Articulated-3D-Gaussian-Splatting/raw/refs/heads/main/Inputs.zip) and **keep it compressed**. It contains the camera data, renders, meshes, saved model and three reference tables.
2. [Open the notebook](https://colab.research.google.com/github/KunalSeth02/Articulated-3D-Gaussian-Splatting/blob/main/Kunal_3D_computer_Vision_project.ipynb) in a CPU runtime. Leave `RETRAIN = False` and choose **Runtime → Run all**.
3. Select **Inputs.zip** when the upload prompt appears. This is the only upload needed.
4. The last cell should verify **132** rows in `views.csv`, **267** in `poses.csv` and **33** in `summary.csv`. To download a fresh `Arm-Results.zip`, set `DOWNLOAD_RESULTS = True` in the first code cell before running.

**Optional training.** To fit the 768 Gaussians again, use a CUDA GPU runtime with PyTorch and set `RETRAIN = True`. This runs 1,800 optimisation steps. New fits may vary, so the automatic comparison against the saved tables runs only in CPU replay mode. The recorded Tesla T4 fit took 11.79 seconds (0.00327 GPU-hours). Peak allocated PyTorch tensor memory was 0.091 GiB. These figures exclude Blender generation and GPU runtime overhead.

**Local Jupyter.** Download the repository and extract its outer ZIP once. Keep [Inputs.zip](Inputs.zip) beside the notebook. From that directory, install the [dependencies](requirements.txt) and open the notebook. Leave `DOWNLOAD_RESULTS = False` for local runs.

```sh
python -m pip install -r requirements.txt
python -m jupyterlab Kunal_3D_computer_Vision_project.ipynb
```

## What the experiment measures

The Blender scene contains a fixed upper link and a moving forearm. Training uses 24 calibrated views of the straight arm. Four other views test the same pose. The same four cameras observe eight unseen motions, giving 32 posed views. The model uses the known rig. The meshes provide a reference for calibration checks and evaluation.

LBS blends two bone transformations into a matrix for each Gaussian. The proposed rule measures contraction from the determinant of that matrix. It then applies a smaller exponent to the singular values where the contraction is stronger. This preserves more of the Gaussian's shape. Hard attachment assigns each Gaussian to one bone, so it also changes the centre trajectories.

### Mean error across eight poses

| Method | Whole-arm CD | Elbow CD | Volume retention gap (pp) |
|---|---:|---:|---:|
| LBS | 0.012911 | 0.024300 | 14.171 |
| Adaptive, λ = 16 | 0.010730 | 0.017079 | 9.759 |
| Rotation only | 0.010710 | 0.017020 | 9.676 |
| Hard attachment | 0.006936 | 0.005144 | 0.224 |

Lower values indicate closer agreement with the Blender meshes. Chamfer distance (CD) is the symmetric mean of unsquared nearest-neighbour distances in Blender units. The grid spacing is 0.01, the density threshold is 0.5 and the elbow radius is 0.30. The volume retention gap is the absolute difference between the predicted and reference percentages of rest volume retained.

Rotation-only transport gives slightly lower errors than the adaptive rule at 0.5. The elbow ranking reverses at 0.3. Hard attachment gives the smallest errors on this rigid robot. All strengths were evaluated on the same eight motions of one synthetic arm.

## Files and data generation

| File | Contents |
|---|---|
| [Inputs.zip](Inputs.zip) | `Arm/data.json`, 60 RGBA views, nine OBJ meshes, `model/arm.npz` and three reference CSVs |
| [results.zip](results.zip) | Per-view and per-pose results, aggregate scores, training measurements, plots and animation |
| [summary.csv](summary.csv) | All 11 geometric variants at thresholds 0.3, 0.5 and 0.7 |
| [rgb.zip](rgb.zip) and [mesh.zip](mesh.zip) | Separate copies of the renders and meshes for inspection |
| [arm.blend](arm.blend) and [build.py](build.py) | Blender scene and script for rebuilding the dataset |

Blender is only needed to regenerate the dataset. Copy `build.py` into an empty directory and run the following command with Blender 4.3.2. It writes `arm.blend`, `data.json`, `mesh/` and `rgb/` beside the script. Existing outputs there will be overwritten.

```sh
blender -b -t 4 --python-exit-code 1 --python build.py
```

## References

- Kerbl et al. (2023). [3D Gaussian Splatting for Real-Time Radiance Field Rendering](https://arxiv.org/abs/2308.04079).
- Zioulis et al. (2025). [On the Skinning of Gaussian Avatars](https://arxiv.org/abs/2509.11411).
