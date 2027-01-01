"""Entry point for the macOS app and its mounted-image smoke test."""

import sys

from anatomia_app.main import main


def verify_render(plotter, label: str, *, volume=False) -> None:
    import numpy as np

    pixels = plotter.screenshot(return_img=True)
    if pixels is None:
        raise RuntimeError(f"Renderização indisponível para {label}.")
    height, width = pixels.shape[:2]
    center = pixels[height // 4 : 3 * height // 4, width // 4 : 3 * width // 4, :3]
    # The empty atlas has a vertical gradient and an axes widget in the corner.
    if np.ptp(center, axis=1).max() < 8:
        raise RuntimeError(f"Renderização vazia para {label}.")
    if volume and np.count_nonzero(center.mean(axis=2) > 65) < 50:
        raise RuntimeError(f"Volume sem detalhes visíveis para {label}.")


def verify_bundle() -> None:
    from PySide6.QtWidgets import QApplication
    from anatomia_app.ct_viewer import CTViewer, PLANES, VOLUMES
    from anatomia_app.main_window import AnatomyWindow, apply_theme
    from anatomia_app.references import REFERENCES
    from anatomia_app.zanatomy import BUNDLED_DATA_DIR, installed_data_dir

    if installed_data_dir() != BUNDLED_DATA_DIR:
        raise RuntimeError("O teste precisa usar o atlas distribuído dentro do aplicativo.")
    app = QApplication(sys.argv)
    apply_theme(app)
    window = AnatomyWindow()
    window.show()
    app.processEvents()
    for profile, references in REFERENCES.items():
        window.profile_selector.setCurrentIndex(window.profile_selector.findData(profile))
        if window.ct_action.isEnabled() != (profile == "feminino"):
            raise RuntimeError(f"Acesso às tomografias incorreto para {profile}.")
        for key, _label in references:
            window.reference_selector.setCurrentIndex(window.reference_selector.findData(key))
            app.processEvents()
            if window.atlas.anatomical_profile != profile or window.reference != key:
                raise RuntimeError(f"Falha ao abrir {profile}/{key} no pacote macOS.")
            window.plotter.render()
            verify_render(window.plotter, f"{profile}/{key}")
            print(f"{profile}/{key}: {window.atlas.structure_count} estruturas", flush=True)
    viewer = CTViewer(window)
    viewer.show()
    for index, (label, _) in enumerate(VOLUMES):
        viewer.plane.setCurrentIndex(0)
        viewer.source.setCurrentIndex(index)
        for plane in range(len(PLANES)):
            viewer.plane.setCurrentIndex(plane)
            viewer.slider.setValue(viewer.slider.maximum() // 3)
            app.processEvents()
            if viewer.image.pixmap().isNull():
                raise RuntimeError(f"Corte vazio para {label}/{PLANES[plane]}.")
        viewer.plane.setCurrentText("Volume 3D")
        app.processEvents()
        verify_render(viewer.plotter, label, volume=True)
        print(f"{label}: três planos e volume 3D", flush=True)
    viewer.close()
    window.close()


if __name__ == "__main__":
    if sys.argv[1:] == ["--verify-bundle"]:
        verify_bundle()
    else:
        raise SystemExit(main())
