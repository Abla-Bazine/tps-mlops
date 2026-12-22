"""Captures d'ecran des applications du TP 11, prises avec le navigateur Brave du poste
(pilote par Playwright, sans fenetre). Usage : python captures/capturer.py SCENARIO
Scenarios : flask_v1, flask_v2, django, django_api_arretee, admin, mobile, mobile_erreur"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BRAVE = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
DOSSIER = Path(__file__).parent
FLASK, DJANGO, MOBILE = "http://localhost:5000", "http://localhost:8080", "http://localhost:8081"


def flask_formulaire(page, montant, nom):
    page.goto(FLASK)
    page.fill("input[name=montant]", montant)
    page.click("button")
    page.wait_for_load_state()
    page.screenshot(path=DOSSIER / nom, full_page=True)


def django_formulaire(page, montant, anciennete, freq, nuit, nom, sans_controle=False):
    page.goto(DJANGO)
    page.fill("#id_montant", montant)
    page.fill("#id_anciennete", anciennete)
    page.fill("#id_freq_24h", freq)
    page.set_checked("#id_nuit", nuit)
    if sans_controle:                       # comme F12 : document.forms[0].noValidate = true
        page.evaluate("document.forms[0].noValidate = true")
    page.click("button")
    page.wait_for_load_state()
    page.screenshot(path=DOSSIER / nom, full_page=True)


def mobile(page, montant, nom, attente="Probabilite"):
    page.goto(MOBILE)
    page.get_by_text("Verifier").wait_for(timeout=120_000)    # premiere compilation Expo
    champ = page.locator("input").first
    champ.fill(montant)
    page.get_by_text("Verifier").click()
    page.get_by_text(attente).first.wait_for(timeout=20_000)
    page.screenshot(path=DOSSIER / nom)
    texte = page.inner_text("body").split("Verifier", 1)[-1]          # ce qui est affiche sous le bouton
    print("ecran :", " | ".join(l.strip() for l in texte.splitlines() if l.strip()))


def main(scenario):
    with sync_playwright() as p:
        navigateur = p.chromium.launch(executable_path=BRAVE, headless=True)
        taille = {"width": 390, "height": 844} if scenario.startswith("mobile") else {"width": 760, "height": 640}
        page = navigateur.new_page(viewport=taille, locale="fr-FR")
        if scenario == "flask_v1":
            flask_formulaire(page, "1800", "flask_1_benali.png")
            flask_formulaire(page, "-5", "flask_2_moins5_v1.png")
        elif scenario == "flask_v2":
            flask_formulaire(page, "-5", "flask_3_moins5_v2.png")
        elif scenario == "django":
            django_formulaire(page, "1800", "30", "4", True, "django_1_benali.png")
            django_formulaire(page, "-5", "30", "4", True, "django_2_moins5.png", sans_controle=True)
        elif scenario == "django_api_arretee":
            django_formulaire(page, "1800", "30", "4", True, "django_3_api_arretee.png")
        elif scenario == "admin":
            page.goto(DJANGO + "/admin/login/?next=/admin/fraude/verification/")
            page.fill("#id_username", "prof")
            page.fill("#id_password", sys.argv[2])
            page.click("input[type=submit]")
            page.wait_for_load_state()
            page.set_viewport_size({"width": 1500, "height": 520})
            page.screenshot(path=DOSSIER / "django_4_admin.png", full_page=True)
        elif scenario == "mobile":
            page.goto(MOBILE)
            page.get_by_text("Verifier").wait_for(timeout=120_000)
            page.screenshot(path=DOSSIER / "mobile_1_formulaire.png")
            mobile(page, "1800", "mobile_3_resultat.png")
        elif scenario == "mobile_erreur":
            mobile(page, "-5", "mobile_4_erreur.png", attente="Donnees saisies invalides.")
        elif scenario == "mobile_chargement":               # etat 2, pendant l'attente
            page.goto(MOBILE)
            page.get_by_text("Verifier").wait_for(timeout=120_000)
            page.get_by_text("Verifier").click()
            page.wait_for_timeout(1500)
            page.screenshot(path=DOSSIER / "mobile_2_chargement.png")
        elif scenario.startswith("mobile_test"):             # mobile_test<N> MESSAGE
            console = []
            page.on("console", lambda m: console.append(m.text) if m.type == "error" else None)
            mobile(page, "1800", f"plan_{scenario}.png", attente=sys.argv[2])
            for ligne in console:
                print("console du navigateur :", ligne)
        navigateur.close()
    print("captures enregistrees pour", scenario)


if __name__ == "__main__":
    main(sys.argv[1])
