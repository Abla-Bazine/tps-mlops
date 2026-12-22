"""TP8 etape 12 : construit le workflow Orange Explain avec les vrais widgets,
hors ecran, releve les resultats, fait des captures et ecrit le .ows."""
import base64, os, pickle, sys, json
import xml.etree.ElementTree as ET
os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ["QT_QPA_FONTDIR"] = "C:/Windows/Fonts"
sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"C:/Users/pc/Desktop/tp-mlops"
OUT = ROOT + "/tp08/workflows"
CAP = ROOT + "/tp08/artifacts/reports"

from orangewidget.tests.base import WidgetTest
from orangewidget.tests.utils import simulate
from AnyQt.QtWidgets import QComboBox

class T(WidgetTest):
    def runTest(self):
        pass

T.setUpClass()
t = T()
t.setUp()

from Orange.widgets.data.owfile import OWFile
from Orange.widgets.data.owdatasampler import OWDataSampler
from Orange.widgets.model.owrandomforest import OWRandomForest
from orangecontrib.explain.widgets.owpermutationimportance import OWPermutationImportance
from orangecontrib.explain.widgets.owexplainmodel import OWExplainModel
from orangecontrib.explain.widgets.owice import OWICE
from orangecontrib.explain.widgets.owexplainprediction import OWExplainPrediction

# reglages File / Data Sampler / Random Forest repris du workflow du TP 5
tp5 = ET.parse(ROOT + "/fraude-tp5.ows").getroot()
props = {p.get("node_id"): p for p in tp5.find("node_properties")}
def tp5_settings(nid):
    p = props[nid]
    if p.get("format") == "pickle":
        s = pickle.loads(base64.b64decode(p.text))
    else:
        import ast
        s = ast.literal_eval(p.text)
    s.pop("savedWidgetGeometry", None)
    return s

def wait(w):
    t.wait_until_finished(widget=w, timeout=600000)

def combo_with(w, items):
    for c in w.findChildren(QComboBox):
        vals = [c.itemText(i) for i in range(c.count())]
        if all(i in vals for i in items):
            return c, vals
    raise RuntimeError(f"combo {items} introuvable dans {w.name}")

def set_combo(w, items, value):
    c, vals = combo_with(w, items)
    simulate.combobox_activate_index(c, vals.index(value))

f_tx = t.create_widget(OWFile, stored_settings=tp5_settings("0"))
wait(f_tx)
data = t.get_output(f_tx.Outputs.data, widget=f_tx)
print("transactions :", len(data), "lignes ; cible :", data.domain.class_var,
      data.domain.class_var.values, "; nuit :", type(data.domain["nuit"]).__name__)

sampler = t.create_widget(OWDataSampler, stored_settings=tp5_settings("2"))
t.send_signal(sampler.Inputs.data, data, widget=sampler)
sample = t.get_output(sampler.Outputs.data_sample, widget=sampler)
remaining = t.get_output(sampler.Outputs.remaining_data, widget=sampler)
print("Data Sample :", len(sample), "; Remaining Data :", len(remaining))

rf = t.create_widget(OWRandomForest, stored_settings=tp5_settings("7"))
print("Random Forest : n_estimators =", rf.n_estimators, "; replicable =", rf.use_random_state)
t.send_signal(rf.Inputs.data, sample, widget=rf)
wait(rf)
model = t.get_output(rf.Outputs.model, widget=rf)

benali_path = OUT + "/benali.csv"
f_b = t.create_widget(OWFile)
f_b.add_path(benali_path)
f_b.load_data()
wait(f_b)
benali = t.get_output(f_b.Outputs.data, widget=f_b)
print("benali :", benali, "; nuit :", type(benali.domain["nuit"]).__name__)

res = {}

fi = t.create_widget(OWPermutationImportance)
t.send_signal(fi.Inputs.data, remaining, widget=fi)
t.send_signal(fi.Inputs.model, model, widget=fi)
wait(fi)
r = fi.results
x = r.x  # (n_attrs, n_repeats)
import numpy as np
means = x.mean(axis=1)
order = np.argsort(-means)
res["feature_importance"] = [(r.names[i], round(float(means[i]), 3)) for i in order]
c, vals = combo_with(fi, ["AUC"]) if any("AUC" in [cc.itemText(i) for i in range(cc.count())] for cc in fi.findChildren(QComboBox)) else (None, None)
res["feature_importance_score"] = vals[c.currentIndex()] if c else "?"
print("Feature Importance :", res["feature_importance_score"], res["feature_importance"])

em = t.create_widget(OWExplainModel)
t.send_signal(em.Inputs.data, remaining, widget=em)
t.send_signal(em.Inputs.model, model, widget=em)
wait(em)
set_combo(em, ["0", "1"], "1")
wait(em)
xs = em.results.x[em.target_index]
names = em.results.names
mabs = np.abs(xs).mean(axis=0)
res["explain_model_mean_abs"] = sorted([(names[i], round(float(mabs[i]), 3)) for i in range(len(names))], key=lambda a: -a[1])
print("Explain Model (classe", em.target_index, ") moyenne |SHAP| :", res["explain_model_mean_abs"])

ice = t.create_widget(OWICE)
t.send_signal(ice.Inputs.data, remaining, widget=ice)
t.send_signal(ice.Inputs.model, model, widget=ice)
wait(ice)
set_combo(ice, ["0", "1"], "1")
wait(ice)
from AnyQt.QtCore import QItemSelectionModel
view = ice._features_view
pm = view.model()
idx = [pm.index(i, 0) for i in range(pm.rowCount()) if pm.index(i, 0).data() == "montant"][0]
view.selectionModel().select(idx, QItemSelectionModel.ClearAndSelect)
wait(ice)
ir = ice._OWICE__results
xv = np.asarray(ir.x_data)
ya = np.asarray(ir.y_average[ice.target_index])
ya_c = ya - ya[0]
res["ice_montant_moyenne_centree"] = [(round(float(xv[i]), 1), round(float(ya_c[i]), 3))
                                      for i in np.linspace(0, len(xv) - 1, 6).astype(int)]
print("ICE : variable", ice.feature, "; classe", ice.target_index, "; centre", ice.centered,
      "; courbe moyenne (centree) :", res["ice_montant_moyenne_centree"])

ep = t.create_widget(OWExplainPrediction)
t.send_signal(ep.Inputs.model, model, widget=ep)
t.send_signal(ep.Inputs.background_data, sample, widget=ep)
t.send_signal(ep.Inputs.data, benali, widget=ep)
wait(ep)
set_combo(ep, ["0", "1"], "1")
wait(ep)
r = ep._OWExplainPrediction__results
vals = r.values[ep.target_index][0, :]
names_ = [a.name for a in r.transformed_data.domain.attributes]
res["explain_prediction"] = {
    "widget": [ep.mo_info, ep.bv_info],
    "prediction_classe_1": round(float(r.predictions[0][ep.target_index]), 4),
    "valeur_de_base_classe_1": round(float(r.base_value[ep.target_index]), 4),
    "contributions": {n: round(float(v), 4) for n, v in zip(names_, vals)},
    "somme_contributions": round(float(vals.sum()), 4),
}
print("Explain Prediction :", json.dumps(res["explain_prediction"], ensure_ascii=False))

# captures
for w, name in [(fi, "orange_feature_importance"), (em, "orange_explain_model"),
                (ice, "orange_ice_montant"), (ep, "orange_explain_prediction")]:
    w.resize(1100, 650)
    w.show()
    t.process_events()
    w.grab().save(f"{CAP}/{name}.png")

json.dump(res, open(OUT + "/resultats_orange.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# workflow .ows : noeuds, liens et reglages reels des widgets
nodes = [
    ("File", "Orange.widgets.data.owfile.OWFile", "Orange3", (40, 150), f_tx),
    ("Data Sampler", "Orange.widgets.data.owdatasampler.OWDataSampler", "Orange3", (180, 150), sampler),
    ("Random Forest", "Orange.widgets.model.owrandomforest.OWRandomForest", "Orange3", (330, 60), rf),
    ("Feature Importance", "orangecontrib.explain.widgets.owpermutationimportance.OWPermutationImportance", "Orange3-Explain", (560, 0), fi),
    ("Explain Model", "orangecontrib.explain.widgets.owexplainmodel.OWExplainModel", "Orange3-Explain", (560, 110), em),
    ("ICE", "orangecontrib.explain.widgets.owice.OWICE", "Orange3-Explain", (560, 220), ice),
    ("Explain Prediction", "orangecontrib.explain.widgets.owexplainprediction.OWExplainPrediction", "Orange3-Explain", (560, 340), ep),
    ("File (benali.csv)", "Orange.widgets.data.owfile.OWFile", "Orange3", (330, 380), f_b),
]
links = [  # source, sink, source_channel, sink_channel, src_id, sink_id
    (0, 1, "Data", "Data", "data", "data"),
    (1, 2, "Data Sample", "Data", "data_sample", "data"),
    (2, 3, "Model", "Model", "model", "model"),
    (1, 3, "Remaining Data", "Data", "remaining_data", "data"),
    (2, 4, "Model", "Model", "model", "model"),
    (1, 4, "Remaining Data", "Data", "remaining_data", "data"),
    (2, 5, "Model", "Model", "model", "model"),
    (1, 5, "Remaining Data", "Data", "remaining_data", "data"),
    (2, 6, "Model", "Model", "model", "model"),
    (1, 6, "Data Sample", "Background Data", "data_sample", "background_data"),
    (7, 6, "Data", "Data", "data", "data"),
]
scheme = ET.Element("scheme", version="2.0", title="explication-tp8", description="TP 8 etape 12 : explications SHAP de la foret (Orange Explain)")
en = ET.SubElement(scheme, "nodes")
for i, (name, qn, proj, pos, w) in enumerate(nodes):
    ET.SubElement(en, "node", id=str(i), name=name.split(" (")[0], qualified_name=qn, project_name=proj,
                  version="", title=name, position=f"({pos[0]:.1f}, {pos[1]:.1f})")
el = ET.SubElement(scheme, "links")
for i, (s, k, sc, kc, sid, kid) in enumerate(links):
    ET.SubElement(el, "link", id=str(i), source_node_id=str(s), sink_node_id=str(k), source_channel=sc,
                  sink_channel=kc, enabled="true", source_channel_id=sid, sink_channel_id=kid)
ET.SubElement(scheme, "annotations")
ET.SubElement(scheme, "thumbnail")
ep_ = ET.SubElement(scheme, "node_properties")
for i, (name, qn, proj, pos, w) in enumerate(nodes):
    data_ = w.settingsHandler.pack_data(w)
    data_.pop("savedWidgetGeometry", None)
    p = ET.SubElement(ep_, "properties", node_id=str(i), format="pickle")
    p.text = base64.encodebytes(pickle.dumps(data_, protocol=4)).decode("ascii")
ET.SubElement(scheme, "session_state")
ET.indent(scheme, "\t")
ET.ElementTree(scheme).write(OUT + "/explication-tp8.ows", encoding="utf-8", xml_declaration=True)
print("ecrit :", OUT + "/explication-tp8.ows")
