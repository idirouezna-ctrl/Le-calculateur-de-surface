# backend/src/analysis/surface_estimator.py
from __future__ import annotations
import logging
from pathlib import Path
from PIL import Image

logger = logging.getLogger(__name__)

class SurfaceEstimator:
    """Estime la surface plantable d'un jardin depuis les perspective markers."""

    def estimate(self, photo_path_or_width: str | Path | int, photo_height_px: int | None = None, markers: list[dict] = None) -> dict:
        """Calcule la surface géométrique visible au sol et la surface plantable.
        
        Args:
            photo_path_or_width: Chemin vers la photo (pour lecture auto via PIL) OU largeur en pixels.
            photo_height_px: Hauteur en pixels (uniquement si le premier paramètre est une largeur int).
            markers: Liste des 4 dictionnaires de markers envoyés par David.
            
        Returns:
            Dictionnaire contenant les surfaces calculées et les échelles de perspective.
        """
        # 1. Résolution des dimensions de la photo (Pillow automatique si chemin fourni)
        if isinstance(photo_path_or_width, (str, Path)):
            try:
                with Image.open(photo_path_or_width) as img:
                    photo_width_px, photo_height_px = img.size
            except Exception as exc:
                logger.error(f"[surface_estimator] Échec de lecture des dimensions PIL: {exc}")
                raise ValueError(f"Fichier image invalide ou introuvable: {photo_path_or_width}")
        else:
            photo_width_px = photo_path_or_width
            if photo_height_px is None:
                raise ValueError("photo_height_px doit être fourni si la largeur est un entier.")

        if not markers or len(markers) != 4:
            raise ValueError("Le pipeline requiert exactement 4 perspective markers.")

        # Tri des markers par coordonnée Y pour séparer l'arrière-plan (haut) du premier plan (bas)
        sorted_markers = sorted(markers, key=lambda m: m['y'])
        top_markers = sorted_markers[:2]      # Les 2 plus hauts dans la photo (y faible)
        bottom_markers = sorted_markers[2:]   # Les 2 plus bas dans la photo (y élevé)

        # 2. Calcul des échelles locales (pixels par centimètre, puis pixels par mètre)
        # Échelle en haut (Arrière-plan) : hauteur moyenne des silhouettes / 170cm
        scale_top_px_cm = (top_markers[0]['height_px'] + top_markers[1]['height_px']) / 2 / 170
        scale_top_px_m = scale_top_px_cm * 100

        # Échelle en bas (Premier plan) : hauteur moyenne des silhouettes / 170cm
        scale_bottom_px_cm = (bottom_markers[0]['height_px'] + bottom_markers[1]['height_px']) / 2 / 170
        scale_bottom_px_m = scale_bottom_px_cm * 100

        # 3. Conversion des dimensions pixels de la photo en dimensions réelles (mètres)
        width_top_m = photo_width_px / scale_top_px_m
        width_bottom_m = photo_width_px / scale_bottom_px_m

        # 4. Calcul de la profondeur apparente (en pixels puis en mètres)
        # On calcule l'écart vertical moyen entre la ligne d'arrière-plan et la ligne de premier plan
        avg_y_top = (top_markers[0]['y'] + top_markers[1]['y']) / 2
        avg_y_bottom = (bottom_markers[0]['y'] + bottom_markers[1]['y']) / 2
        depth_px = avg_y_bottom - avg_y_top

        # Échelle moyenne appliquée à l'axe de profondeur (interpolation linéaire médiane)
        avg_scale_px_m = (scale_top_px_m + scale_bottom_px_m) / 2
        depth_m = depth_px / avg_scale_px_m

        # 5. Calcul de la surface du trapèze de projection au sol
        surface_totale_m2 = ((width_top_m + width_bottom_m) / 2) * depth_m

        # Hypothèse métier documentée : 80% de la surface visible est réellement plantable
        # (Les 20% restants sont réservés aux zones de vie, terrasses dures, ou allées de passage)
        RATIO_PLANTABLE = 0.80
        surface_plantable_m2 = surface_totale_m2 * RATIO_PLANTABLE

        return {
            "surface_totale_m2": round(surface_totale_m2, 1),
            "surface_plantable_m2": round(surface_plantable_m2, 1),
            "scale_top": round(scale_top_px_cm, 3),
            "scale_bottom": round(scale_bottom_px_cm, 3),
            "scale_moyenne": round((scale_top_px_cm + scale_bottom_px_cm) / 2, 3)
        }