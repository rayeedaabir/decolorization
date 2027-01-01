"""The Vision Transformer that the ablation studies use as a learned selector.

It reads a 128 x 128 thumbnail and gives one score per prototype of the codebook. The released
method has no network: it chooses with the energy of Lu et al. (pipeline.py). The training code is
in selectors_v2.py; ablate.py runs it.
"""
import numpy as np
from PIL import Image
import torch, torch.nn as nn, torch.nn.functional as F
from cues import cue_bank, fuse_cues, BT709

IMG = 128


class FusionSelector(nn.Module):
    """image -> logits over the codebook of cue weightings."""
    def __init__(self, n_proto, img=IMG, patch=16, dim=64, depth=3, heads=4):
        super().__init__()
        n = (img // patch) ** 2
        self.patch = nn.Conv2d(3, dim, patch, patch)
        self.cls = nn.Parameter(torch.zeros(1, 1, dim))
        self.pos = nn.Parameter(torch.zeros(1, n + 1, dim))
        layer = nn.TransformerEncoderLayer(dim, heads, dim * 2, batch_first=True,
                                           activation="gelu", dropout=0.0)
        self.enc = nn.TransformerEncoder(layer, depth)
        self.head = nn.Sequential(nn.LayerNorm(dim), nn.Linear(dim, n_proto))

    def forward(self, x):
        x = self.patch(x).flatten(2).transpose(1, 2)
        x = torch.cat([self.cls.expand(x.size(0), -1, -1), x], 1) + self.pos
        return self.head(self.enc(x)[:, 0])          # (B, K) logits


def load_state_dict(checkpoint, device):
    """Accept a bare state_dict and the {state_dict, meta} format."""
    try:
        obj = torch.load(checkpoint, map_location=device, weights_only=False)
    except TypeError:                       # torch < 1.13 has no weights_only kwarg
        obj = torch.load(checkpoint, map_location=device)
    if isinstance(obj, dict) and "state_dict" in obj:
        return obj["state_dict"]
    return obj


def load_decolorizer(checkpoint, codebook="codebook.npz", device=None):
    """rgb -> gray using the ViT-selected prototype:  --decolorizer vit:fusion_vit.pt"""
    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    protos = np.load(codebook)["protos"]
    model = FusionSelector(len(protos)).to(device)
    model.load_state_dict(load_state_dict(checkpoint, device)); model.eval()

    @torch.no_grad()
    def dec(rgb):
        rgb = np.asarray(rgb, np.float64)
        if rgb.max() > 1:
            rgb = rgb / 255.0
        small = np.asarray(Image.fromarray((rgb * 255).astype("uint8")).resize((IMG, IMG)),
                           np.float32) / 255
        x = torch.from_numpy(small).permute(2, 0, 1)[None].to(device)
        j = int(model(x)[0].argmax().item())
        return fuse_cues(cue_bank(rgb), protos[j])
    return dec
