"""Coordinate MLP image regression with Fourier feature mappings (Tancik et al. 2020, Section 6.2), CPU torch."""
import math

import numpy as np
import torch

DATA_SHA256 = "f0dbc896da577714e1943da0fd1ea0aceb863638e357b5fe546cc2ac2078e841"


def load_split(path, split):
    with np.load(path, allow_pickle=False) as z:
        return z[f"{split}_data"]


def crop_grids(img_u8, crop):
    """Center crop, then train on the even subgrid and test on the odd offset subgrid (paper Appendix E.1)."""
    h, w, _ = img_u8.shape
    top, left = (h - crop) // 2, (w - crop) // 2
    y = img_u8[top:top + crop, left:left + crop].astype(np.float32) / 255.0
    n = crop // 2
    axis = np.arange(n, dtype=np.float32) / n
    xx, yy = np.meshgrid(axis, axis, indexing="ij")
    train_x = np.stack([xx, yy], -1).reshape(-1, 2)
    test_x = train_x + 0.5 / n
    return (torch.from_numpy(train_x), torch.from_numpy(y[::2, ::2].reshape(-1, 3).copy()),
            torch.from_numpy(test_x), torch.from_numpy(y[1::2, 1::2].reshape(-1, 3).copy()))


def frequencies(kind, scale, m=256, seed=0, angle_deg=0.0):
    """Return B (k x 2) for the mapping gamma(v) = [sin(2 pi v B^T), cos(2 pi v B^T)], or None for no mapping."""
    if kind == "none":
        return None
    if kind == "basic":
        b = np.eye(2)
    elif kind == "posenc":
        mags = 2.0 ** np.linspace(0, scale, m // 2) - 1.0
        b = np.concatenate([np.outer(mags, [1.0, 0.0]), np.outer(mags, [0.0, 1.0])])
    elif kind == "gaussian":
        b = np.random.default_rng(seed).normal(0.0, scale, size=(m, 2))
    else:
        raise ValueError(kind)
    t = math.radians(angle_deg)
    rot = np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]])
    return torch.tensor(b @ rot.T, dtype=torch.float32)


def encode(x, b):
    if b is None:
        return x
    proj = 2 * math.pi * x @ b.T
    return torch.cat([torch.sin(proj), torch.cos(proj)], -1)


def mlp(d_in, width=256, depth=4, seed=0):
    torch.manual_seed(seed)
    layers, d = [], d_in
    for _ in range(depth - 1):
        layers += [torch.nn.Linear(d, width), torch.nn.ReLU()]
        d = width
    layers += [torch.nn.Linear(d, 3), torch.nn.Sigmoid()]
    return torch.nn.Sequential(*layers)


def psnr(pred, target):
    return float(-10.0 * torch.log10(torch.mean((pred - target) ** 2)))


def fit(img_u8, kind, scale, lr, steps, crop=256, seed=0, angle_deg=0.0):
    tx, ty, vx, vy = crop_grids(img_u8, crop)
    b = frequencies(kind, scale, seed=seed, angle_deg=angle_deg)
    ftx, fvx = encode(tx, b), encode(vx, b)
    net = mlp(ftx.shape[1], seed=seed)
    opt = torch.optim.Adam(net.parameters(), lr=lr, betas=(0.9, 0.999), eps=1e-8)
    for _ in range(steps):
        opt.zero_grad()
        loss = torch.mean((net(ftx) - ty) ** 2)
        loss.backward()
        opt.step()
    with torch.no_grad():
        return {"train_psnr": psnr(net(ftx), ty), "test_psnr": psnr(net(fvx), vy)}
