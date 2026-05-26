# backend/scripts/test_surface_estimation.py
import sys
from pathlib import Path

# On force Python à regarder dans le dossier "scripts" et "cultivar" de ton workspace
_WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_WORKSPACE_ROOT / "scripts"))
sys.path.insert(0, str(_WORKSPACE_ROOT / "cultivar"))

# Imports directs sans le préfixe 'src.analysis.'
from surface_estimator import SurfaceEstimator
from plant_count_estimator import PlantCountEstimator

def run_demo():
    print("=" * 65)
    print("🧪 RUNNING ECO-FINOPS TEST: SURFACE & DENSITY ESTIMATOR")
    print("=" * 65)

    # 1. Jeu de données de test simulé (En attendant tes photos réelles dans data/test_photos/)
    scenarii_test = [
        {
            "nom": "Monaco - Petit Balcon Urbain",
            "type_espace": "balcon",
            "style": "Contemporain",
            "width": 800, "height": 600,
            "markers": [
                {"x": 100, "y": 250, "height_px": 55},
                {"x": 700, "y": 250, "height_px": 55},
                {"x": 80, "y": 550, "height_px": 120},
                {"x": 720, "y": 550, "height_px": 120}
            ]
        },
        {
            "nom": "Bordeaux - Petite Terrasse Méditerranéenne",
            "type_espace": "terrasse",
            "style": "Méditerranéen",
            "width": 1200, "height": 800,
            "markers": [
                {"x": 150, "y": 200, "height_px": 60},
                {"x": 1050, "y": 200, "height_px": 60},
                {"x": 100, "y": 750, "height_px": 210},
                {"x": 1100, "y": 750, "height_px": 210}
            ]
        },
        {
            "nom": "Normandie - Grand Jardin Anglais",
            "type_espace": "jardin",
            "style": "Anglais",
            "width": 1920, "height": 1080,
            "markers": [
                {"x": 200, "y": 300, "height_px": 45},
                {"x": 1700, "y": 310, "height_px": 48},
                {"x": 150, "y": 950, "height_px": 240},
                {"x": 1800, "y": 940, "height_px": 250}
            ]
        }
    ]

    surface_tool = SurfaceEstimator()
    count_tool = PlantCountEstimator()

    # 2. Exécution et rendu d'analyse
    for sc in scenarii_test:
        print(f"\n📸 ÉVALUATION : {sc['nom'].upper()}")
        print(f"   Configuration : {sc['type_espace']} | Style demandé : {sc['style']}")
        print("-" * 50)
        
        # Calcul de la surface (Étape 2)
        surf_res = surface_tool.estimate(sc["width"], sc["height"], sc["markers"])
        print(f"   📐 Surface Totale Visible : {surf_res['surface_totale_m2']} m²")
        print(f"   🌱 Surface Utile Plantable: {surf_res['surface_plantable_m2']} m²")
        print(f"      [Échelle arrière-plan: {surf_res['scale_top']} px/cm | Premier plan: {surf_res['scale_bottom']} px/cm]")

        # Évaluation pour 3 styles de comparaison différents pour le débrief (Étape 3)
        styles_comparaison = [sc["style"], "Japonais", "Anglais"]
        # Utilisation d'un set unique pour éviter de dupliquer si le style de base est déjà Japonais ou Anglais
        styles_comparaison = list(dict.fromkeys(styles_comparaison))

        print("\n   🔢 Volume de plantes estimé selon la variance de style :")
        for st in styles_comparaison:
            counts = count_tool.estimate(surf_res["surface_plantable_m2"], sc["type_espace"], st)
            print(f"      * Style [{st:<14}] ➡️  Idéal: {counts['ideal_plantes']:3d} plantes "
                  f"(Fourchette: {counts['min_plantes']:3d} à {counts['max_plantes']:3d} vgtx | Densité: {counts['densite_appliquee']} /m²)")
    print("\n" + "=" * 65)

if __name__ == "__main__":
    run_demo()