import os
import sys

import numpy as np
import torch

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import fourfeat as ff  # noqa: E402
import run_extension as rx  # noqa: E402


def test_grids_are_offset_halves():
    img = np.arange(16 * 16 * 3, dtype=np.uint8).reshape(16, 16, 3)
    tx, ty, vx, vy = ff.crop_grids(img, 8)
    assert tx.shape == (16, 2) and vx.shape == (16, 2)
    assert torch.allclose(vx - tx, torch.full_like(tx, 0.125))
    assert abs(float(ty[0, 0]) - float(img[4, 4, 0]) / 255.0) < 1e-6
    assert abs(float(vy[0, 0]) - float(img[5, 5, 0]) / 255.0) < 1e-6


def test_rotation_keeps_frequency_magnitudes():
    for kind, scale in (("posenc", 4.0), ("gaussian", 2.5)):
        b0 = ff.frequencies(kind, scale)
        b45 = ff.frequencies(kind, scale, angle_deg=45.0)
        assert torch.allclose(b0.norm(dim=1), b45.norm(dim=1), atol=1e-4)
    b45 = ff.frequencies("posenc", 4.0, angle_deg=45.0)
    top = b45[127]
    assert torch.allclose(top[0].abs(), top[1].abs(), atol=1e-4)


def test_psnr_definition():
    a = torch.zeros(4, 3)
    assert abs(ff.psnr(a + 0.1, a) - 20.0) < 1e-4


def test_runner_refuses_existing_output(tmp_path):
    out = tmp_path / "rows.jsonl"
    out.write_text("x\n")
    try:
        rx.open_output(str(out))
    except FileExistsError:
        return
    raise AssertionError("runner overwrote an existing result file")


def test_runner_refuses_without_seal(tmp_path):
    assert rx.seal_problems(str(tmp_path))


def test_axis_energy_ratio_detects_axis_stripes():
    x = np.arange(512)
    stripes = (127 + 120 * np.sin(2 * np.pi * x / 8.0))[None, :, None].repeat(512, 0).repeat(3, 2).astype(np.uint8)
    diag = (127 + 120 * np.sin(2 * np.pi * (x[:, None] + x[None, :]) / 8.0))[:, :, None].repeat(3, 2).astype(np.uint8)
    assert rx.axis_energy_ratio(stripes) > 10
    assert rx.axis_energy_ratio(diag) < 0.1
