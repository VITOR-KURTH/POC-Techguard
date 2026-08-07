#!/usr/bin/env python3
"""
convert_ndvi_tif_to_png.py

Converte os 3 GeoTIFFs de NDVI (antes / depois / diferença) do evento de
Blumenau/SC (13/10/2023) em PNGs coloridos, prontos para o dashboard.

Um .tif não renderiza em <img> no navegador — este script aplica um colormap,
adiciona uma legenda (colorbar) e salva PNGs em dashboard/assets/.

USO
---
    python convert_ndvi_tif_to_png.py \
        --antes caminho/para/ndvi_antes.tif \
        --depois caminho/para/ndvi_depois.tif \
        --diferenca caminho/para/ndvi_diferenca.tif \
        --outdir dashboard/assets

Você pode passar só os arquivos que já tiver (os demais são pulados).

DEPENDÊNCIAS
------------
    pip install rasterio matplotlib numpy

Se rasterio não estiver disponível no seu ambiente (comum em Windows sem
GDAL), instale com:
    pip install rasterio --only-binary=:all:
ou use conda:
    conda install -c conda-forge rasterio

SAÍDA
-----
    dashboard/assets/ndvi_antes.png
    dashboard/assets/ndvi_depois.png
    dashboard/assets/ndvi_diferenca.png

Esses três nomes são os que o dashboard (index.html) espera.
"""

import argparse
import sys
from pathlib import Path

import numpy as np


def _read_tif(path: Path) -> np.ndarray:
    """Lê a primeira banda do GeoTIFF como array float, tratando nodata.

    NDVI "de verdade" vive entre -1 e 1, mas muitos exports (Google Earth
    Engine, Sentinel Hub, etc.) salvam o raster escalado como inteiro, ex.:
      - int16 multiplicado por 10000  (-10000..10000)
      - uint8 remapeado para 0..255
    Se isso não for desfeito, quase todo pixel cai no mesmo extremo do
    colormap e a imagem parece "sem cor" (achatada / cinzenta). Este script
    detecta esse caso pelo range real dos dados e reescala automaticamente.
    """
    try:
        import rasterio
    except ImportError:
        sys.exit(
            "Erro: a biblioteca 'rasterio' não está instalada.\n"
            "Instale com: pip install rasterio matplotlib numpy"
        )

    with rasterio.open(path) as src:
        arr = src.read(1).astype("float64")
        nodata = src.nodata
        if nodata is not None:
            arr = np.where(arr == nodata, np.nan, arr)

    finite = arr[np.isfinite(arr)]
    if finite.size == 0:
        sys.exit(f"Erro: {path} não tem nenhum pixel válido (tudo nodata/NaN).")

    lo, hi = float(np.nanmin(finite)), float(np.nanmax(finite))
    print(f"  range bruto lido: min={lo:.3f}  max={hi:.3f}")

    # já está na faixa esperada do NDVI -> não mexe
    if lo >= -1.5 and hi <= 1.5:
        scale_used = "nenhuma (já estava em -1..1)"
    elif hi <= 255 and lo >= 0:
        arr = (arr / 127.5) - 1.0
        scale_used = "uint8 0..255 -> -1..1"
    elif hi <= 20000 and lo >= -20000:
        arr = arr / 10000.0
        scale_used = "int16 escalado por 10000 -> -1..1"
    else:
        # range desconhecido: normaliza pelo próprio min/max do arquivo
        arr = 2 * (arr - lo) / (hi - lo) - 1.0
        scale_used = f"range desconhecido ({lo:.1f}..{hi:.1f}) -> normalizado min/max para -1..1"
    print(f"  reescala aplicada: {scale_used}")

    # depois de reescalar, qualquer coisa fora de -1.5..1.5 é lixo/nodata residual
    arr = np.where((arr < -1.5) | (arr > 1.5), np.nan, arr)
    return arr


def _save_colored_png(
    arr: np.ndarray,
    out_path: Path,
    cmap_name: str,
    vmin: float,
    vmax: float,
    label: str,
    diverging_center_zero: bool = False,
) -> None:
    import matplotlib

    matplotlib.use("Agg")  # sem display, só para salvar arquivo
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7, 6), dpi=150)

    if diverging_center_zero:
        lim = max(abs(vmin), abs(vmax))
        vmin, vmax = -lim, lim

    im = ax.imshow(arr, cmap=cmap_name, vmin=vmin, vmax=vmax)
    ax.axis("off")

    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
    cbar.set_label(label, fontsize=10)

    fig.patch.set_alpha(0)
    fig.tight_layout(pad=0.4)
    fig.savefig(out_path, transparent=True, bbox_inches="tight")
    plt.close(fig)
    print(f"  -> {out_path}")


def convert_ndvi_snapshot(tif_path: Path, out_path: Path, label: str) -> None:
    """Converte um NDVI absoluto (antes ou depois), escala fixa -1..1."""
    print(f"Lendo {tif_path} ...")
    arr = _read_tif(tif_path)
    _save_colored_png(
        arr,
        out_path,
        cmap_name="RdYlGn",  # vermelho (solo exposto/água) -> verde (vegetação densa)
        vmin=-1.0,
        vmax=1.0,
        label=label,
    )


def convert_ndvi_diff(tif_path: Path, out_path: Path, label: str) -> None:
    """Converte a diferença de NDVI (depois - antes), escala divergente centrada em 0."""
    print(f"Lendo {tif_path} ...")
    arr = _read_tif(tif_path)
    vmax = float(np.nanpercentile(np.abs(arr), 98)) or 0.5
    _save_colored_png(
        arr,
        out_path,
        cmap_name="RdBu",  # vermelho = perda de vegetação, azul = ganho/água
        vmin=-vmax,
        vmax=vmax,
        label=label,
        diverging_center_zero=True,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--antes", type=Path, help="GeoTIFF de NDVI antes do evento")
    parser.add_argument("--depois", type=Path, help="GeoTIFF de NDVI depois do evento")
    parser.add_argument("--diferenca", type=Path, help="GeoTIFF de diferença de NDVI (depois - antes)")
    parser.add_argument(
        "--outdir",
        type=Path,
        default=Path("dashboard/assets"),
        help="Pasta de saída dos PNGs (padrão: dashboard/assets)",
    )
    args = parser.parse_args()

    if not any([args.antes, args.depois, args.diferenca]):
        parser.error("Informe pelo menos um dos: --antes, --depois, --diferenca")

    args.outdir.mkdir(parents=True, exist_ok=True)

    if args.antes:
        convert_ndvi_snapshot(args.antes, args.outdir / "ndvi_antes.png", "NDVI (antes)")
    if args.depois:
        convert_ndvi_snapshot(args.depois, args.outdir / "ndvi_depois.png", "NDVI (depois)")
    if args.diferenca:
        convert_ndvi_diff(args.diferenca, args.outdir / "ndvi_diferenca.png", "Δ NDVI (depois − antes)")

    print("\nPronto. Os PNGs já estão nos nomes que o dashboard espera:")
    print("  ndvi_antes.png, ndvi_depois.png, ndvi_diferenca.png")


if __name__ == "__main__":
    main()