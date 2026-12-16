# Adversarial Vision

**How do vision models and 3D reconstructions fail, and how do you measure it?**

This project started as a hands-on curriculum in adversarial machine learning and
computer vision (FGSM, PGD, adversarial patches, CLIP attacks, detection,
segmentation, depth, multi-view geometry) and grew into a small research lab
for diagnosing a sparse multi-view 3D reconstruction.

The main point: an output that *looks* right, or has a low error number,
can still be wrong. Most of the work here is about building the tools to show
where and why.

![Sparse multi-view reconstruction: front view with original colors, and top view with camera poses and map growth by stage](docs/figures/reconstruction_3d.png)

## Highlights

- **Adversarial ML:** FGSM, untargeted and targeted PGD, transferability across
  CNNs and a ViT, adversarial patches with Expectation Over Transformation, and
  embedding-space attacks on CLIP.
- **Perception:** YOLO detection with occlusion sensitivity, semantic, instance
  and promptable segmentation, and relative monocular depth.
- **Classical 3D vision:** SIFT matching, Fundamental and Essential matrices,
  pose recovery, triangulation, PnP registration and incremental map expansion.
- **Research engineering:** a versioned, hash-checked export of the reconstruction,
  a diagnostics pipeline, an interactive [Rerun](https://rerun.io) recording, and
  an automated test suite.

## Featured experiment: diagnosing a sparse 3D reconstruction

Twelve photos of a figurine, reconstructed from scratch:
views 03 and 04 seed the map, views 05 and 06 are registered with PnP, and two
expansion passes add new points.

| Result | Value |
| --- | ---: |
| Photos / registered cameras | 12 / 4 |
| 3D points (original IDs / distinct positions) | 386 / 364 |
| Points passing the geometry checks | 376 |
| 2D observations / final associations | 897 / 892 |

### Low reprojection error does not mean good geometry

![Triangulation angle versus reprojection error for every point](docs/figures/angle_vs_error.png)

Every rejected point reprojects with **less than 1.2 px of error**, which looks
excellent. They fail because the two cameras saw them from almost the same angle,
or because they land too deep in the scene for the baseline, so their depth is
basically a guess. A single "reprojection error" number would have hidden that.

The diagnostic policy is: positive depth, triangulation angle of at least 2°,
birth-pair error of at most 3 px, and depth of at most 10 baselines. These are
investigation thresholds, not ground truth.

### Experiment 02: verifying propagated feature tracks

When the map expands, the original pipeline passes 3D identities between matched
keypoints with no geometric check. Some of those propagated associations
reproject **hundreds of pixels off** (worst case: 540.9 px). I tested a
reprojection gate on the 34 recorded proposals:

| Gate | Kept | Rejected | Mean error (px) | Max error (px) |
| --- | ---: | ---: | ---: | ---: |
| None | 34 | 0 | 35.36 | 540.90 |
| ≤ 3 px | 27 | 7 | 1.35 | 2.37 |
| ≤ 2 px | 23 | 11 | 1.20 | 1.95 |
| ≤ 1 px | 9 | 25 | 0.73 | 1.00 |

A 3 px gate drops the bad associations while keeping most of the evidence. Full
write-up, including what this experiment can and cannot claim:
[Experiment 02 report](docs/experiment_02_track_verification.md).

### Interactive inspection in Rerun

The reconstruction is exported to a Rerun recording with a five-stage timeline
(seed, register 05, register 06, expand 04–05, expand 05–06), original-color and
diagnostic 3D layers, the camera images, and a metrics table. Details are in the
[Rerun guide](results/rerun_reconstruction/v1/README.md) and the
[v0.2 inspection guide](docs/rerun_inspection_v02.md).

## Try it

The canonical reconstruction is checked into the repo, so you can validate it
with only NumPy. No photos, GPU or PyTorch needed:

```bash
pip install numpy
python -c "from src.canonical_reconstruction import validate_export; print(validate_export('results/canonical_reconstruction/v1'))"
# {'points': 386, 'cameras': 4, 'observations': 897, 'final_associations': 892, 'diagnostic_accepted': 376, 'unique_positions': 364}
```

This checks file hashes, point IDs, camera transforms and cross-file metrics.

Run the tests:

```bash
pip install numpy pytest
python -m pytest tests
```

A few tests need the original photos and notebooks, which aren't in this repo yet.
They fail or skip in a fresh clone, and that's expected.

Setup guides: [macOS (MPS)](docs/setup_macos.md) · [Windows (CUDA)](docs/setup_windows.md) ·
[environments](docs/ENVIRONMENTS.md) · [dependencies](docs/dependency_strategy.md)

## Repository layout

```text
src/        reconstruction export, diagnostics, track verification, Rerun helpers
scripts/    entry points for exports and experiments
tests/      geometry, export and Rerun readback tests
results/    versioned reference artifacts (canonical reconstruction, diagnostics)
docs/       experiment reports, setup guides, figures, case study
notebooks/  the 13-part curriculum
```

## Notebooks

| # | Notebook | What it covers |
| --- | --- | --- |
| 01 | [FGSM](notebooks/01_fgsm_attack.ipynb) | One-step gradient-sign attack on ResNet-18, ε sweep |
| 02 | [PGD](notebooks/02_pgd_attack.ipynb) | Iterative untargeted and targeted attacks, effect of 8-bit quantization |
| 03 | [Transferability](notebooks/03_transferability.ipynb) | ResNet-18 → MobileNetV3 and ViT-B/16, white-box PGD on the ViT |
| 04 | [Adversarial patch + EOT](notebooks/04_adversarial_patch_eot.ipynb) | Optimizing a patch that survives translation, scale and rotation |
| 05 | [CLIP attack](notebooks/05_clip_vlm_attack.ipynb) | Pushing an image embedding toward a different text prompt |
| 06 | [YOLO detection](notebooks/06_yolo_object_detection.ipynb) | Occlusion sensitivity and a localized "make the car disappear" attack |
| 07 | [Segmentation](notebooks/07_image_segmentation.ipynb) | Semantic, instance (Mask R-CNN) and promptable (SAM) segmentation |
| 08 | [Depth](notebooks/08_depth_estimation.ipynb) | Relative monocular depth with per-object analysis |
| 09 | [Camera geometry](notebooks/09_computer_vision_geometry.ipynb) | Pinhole model, projection, stereo and disparity |
| 10 | [Point clouds](notebooks/10_3d_point_clouds.ipynb) | Reconstructing known synthetic geometry |
| 11 | [Feature matching](notebooks/11_feature_matching.ipynb) | SIFT, ratio test, homography verification |
| 12 | [Epipolar geometry](notebooks/12_epipolar_geometry.ipynb) | Fundamental/Essential matrices, pose recovery, two-view triangulation |
| 13 | [Multi-view reconstruction](notebooks/13_multiview_3d_reconstruction.ipynb) | The 4-camera sparse reconstruction featured above |

Models download automatically on first run. The Labrador photo used in 01–05 is
["YellowLabradorLooking new.jpg"](https://commons.wikimedia.org/wiki/File:YellowLabradorLooking_new.jpg)
by Elf (Wikimedia Commons, CC BY-SA 3.0) and is downloaded on first run.
Notebooks 06–08 and 11 expect a street scene at `assets/street.webp`. Street scene
used for educational purposes; original source unknown. Will be replaced on request.

## Limitations

- Shared approximate camera intrinsics, no lens-distortion model, no bundle
  adjustment, and arbitrary monocular scale. 8 of 12 photos are not registered yet.
- No ground-truth 3D model, so the diagnostics measure consistency, not accuracy.
- Most adversarial experiments use a single image, so they show the mechanics of
  each attack and don't measure robustness across a dataset.

## What's next

- Replay the map expansion from a frozen checkpoint, with and without the track gate
- Register more cameras and add bundle adjustment
- Longer term: learned reconstruction (VGGT, 3D Gaussian Splatting) and
  adversarial attacks on 3D pipelines

More detail: [portfolio case study](docs/PORTFOLIO.md) ·
[canonical data format](results/canonical_reconstruction/v1/README.md)

## Hardware

Developed on an M1 Pro Mac (PyTorch MPS) and a Windows desktop with an RTX 4060 (CUDA).
