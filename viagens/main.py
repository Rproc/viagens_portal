import os
from os.path import abspath, dirname, join
import numpy as np
import pandas as pd
from bokeh.io import curdoc
from bokeh.layouts import column, layout
from bokeh.models import ColumnDataSource, Div, Select, TextInput
from bokeh.plotting import figure

BASE_DIR = dirname(abspath(__file__))
DATA_PATH = os.environ.get(
    "VIAGENS_CSV_PATH",
    join(BASE_DIR, "..", "data", "dadosbrutos3.csv"),
)

# Carregamento dos dados
df_raw = pd.read_csv(DATA_PATH, sep=";")

# Conversão de colunas monetárias (formato brasileiro) para float
numeric_cols = [
    "valormultas",
    "valortarifacomercial",
    "valortarifagoverno",
    "valortarifaembarque",
    "valorreembolso",
    "valorbilhete",
    "diferencatarifa",
]
def parse_brl(series):
    s = series.astype(str).str.strip()
    has_both = s.str.contains(".", regex=False) & s.str.contains(",", regex=False)
    s = s.where(~has_both, s.str.replace(".", "", regex=False))
    return pd.to_numeric(s.str.replace(",", ".", regex=False), errors="coerce")


for col in numeric_cols:
    df_raw[col] = parse_brl(df_raw[col])

# Codificação numérica de colunas categóricas para uso nos eixos
df_raw["classetarifarianumerica"] = df_raw["classetarifaria"].astype("category").cat.codes
df_raw["companhiaaereanumerica"] = df_raw["companhiaaerea"].astype("category").cat.codes
df_raw["noshownumerico"] = df_raw["noshow"].astype("category").cat.codes
df_raw["remarcadonumerico"] = df_raw["remarcado"].astype("category").cat.codes
df_raw["situacaobilhetenumerico"] = df_raw["situacaobilhete"].astype("category").cat.codes
df_raw["dataembarque"] = pd.to_datetime(df_raw["dataembarque"], format="%d/%m/%Y")

viagens = df_raw[
    [
        "codigoorgaosuperior",
        "nomeorgaosuperior",
        "codigoorgaosolicitante",
        "nomeorgaosolicitante",
        "dataembarque",
        "valortarifacomercial",
        "companhiaaerea",
        "classetarifaria",
        "noshow",
        "remarcado",
        "valorreembolso",
        "situacaobilhete",
        "classetarifarianumerica",
        "companhiaaereanumerica",
        "noshownumerico",
        "remarcadonumerico",
        "situacaobilhetenumerico",
    ]
]


def load_options(filename):
    path = join(BASE_DIR, filename)
    with open(path, encoding="utf-8") as f:
        items = [item.strip() for item in f.read().split(";") if item.strip()]
    return ["All"] + [item for item in items if item != "All"]


def write_options(filename, series):
    values = np.unique([str(v).strip() for v in series.to_list()])
    path = join(BASE_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(";".join(str(v) for v in values) + ";")
    return ["All"] + [str(v) for v in values if str(v) and str(v) != "All"]


# Atualiza arquivos auxiliares de opções com base no CSV carregado
filter_cols = [
    "nomeorgaosuperior",
    "nomeorgaosolicitante",
    "companhiaaerea",
    "noshow",
    "remarcado",
    "situacaobilhete",
]
for col in filter_cols:
    write_options(f"{col}.txt", viagens[col])

axis_map = {
    "Órgão Superior": "codigoorgaosuperior",
    "Órgão Solicitante": "codigoorgaosolicitante",
    "Valor Tarifa (reais)": "valortarifacomercial",
    "Companhia Aérea": "companhiaaereanumerica",
    "Classe Tarifária (número)": "classetarifarianumerica",
    "No-Show": "noshownumerico",
    "Remarcado": "remarcadonumerico",
    "Valor do Reembolso": "valorreembolso",
    "Situação do Bilhete (número)": "situacaobilhetenumerico",
}

with open(join(BASE_DIR, "description.html"), encoding="utf-8") as f:
    desc = Div(text=f.read(), sizing_mode="stretch_width")

# Controles de filtro
nomeorg = Select(title="Órgão Superior", value="All", options=load_options("nomeorgaosuperior.txt"))
aerea = Select(title="Companhia Aérea", value="All", options=load_options("companhiaaerea.txt"))
orgsolicitante = Select(title="Órgão Solicitante", value="All", options=load_options("nomeorgaosolicitante.txt"))
noshow = Select(title="No-Show", value="All", options=load_options("noshow.txt"))
remarc = Select(title="Viagem Remarcada", value="All", options=load_options("remarcado.txt"))
bilhete = Select(title="Situação do Bilhete", value="All", options=load_options("situacaobilhete.txt"))
min_date = TextInput(title="Data de Início (dia/mês/ano)")
max_date = TextInput(title="Data de Término (dia/mês/ano)")

x_axis = Select(title="Eixo X", options=sorted(axis_map.keys()), value="Classe Tarifária (número)")
y_axis = Select(title="Eixo Y", options=sorted(axis_map.keys()), value="Valor Tarifa (reais)")

source = ColumnDataSource(
    data=dict(
        x=[],
        y=[],
        nomeorgaosuperior=[],
        year=[],
        nomeorgaosolicitante=[],
        classetarifaria=[],
        valortarifacomercial=[],
        situacaobilhete=[],
        companhiaaerea=[],
    )
)

TOOLTIPS = [
    ("Órgão Superior", "@nomeorgaosuperior"),
    ("Órgão Solicitante", "@nomeorgaosolicitante"),
    ("Classe Tarifária", "@classetarifaria"),
    ("Valor Tarifa", "@valortarifacomercial"),
    ("Situação do Bilhete", "@situacaobilhete"),
    ("Companhia Aérea", "@companhiaaerea"),
]

p = figure(
    plot_height=600,
    plot_width=700,
    title="",
    toolbar_location=None,
    tooltips=TOOLTIPS,
    sizing_mode="scale_both",
    tools="wheel_zoom",
)
p.circle(x="x", y="y", source=source, size=7, line_color=None)


def update_solicitantes(selected):
    orgsolicitante.options = write_options(
        "nomeorgaosolicitante.txt", selected["nomeorgaosolicitante"]
    )


def select_viagens():
    nomeorg_val = nomeorg.value
    aerea_val = aerea.value
    orgsolicitante_val = orgsolicitante.value
    noshow_val = noshow.value
    remarc_val = remarc.value
    bilhete_val = bilhete.value
    d1 = min_date.value.strip() or "01/04/2015"
    d2 = max_date.value.strip() or "16/01/2020"

    date_min = pd.to_datetime(d1, format="%d/%m/%Y")
    date_max = pd.to_datetime(d2, format="%d/%m/%Y")

    selected = viagens[
        (viagens.dataembarque >= date_min) & (viagens.dataembarque <= date_max)
    ]
    if nomeorg_val != "All":
        selected = selected[selected.nomeorgaosuperior.str.contains(nomeorg_val, regex=False, na=False)]
        update_solicitantes(selected)
    if aerea_val != "All":
        selected = selected[selected.companhiaaerea.str.contains(aerea_val, regex=False, na=False)]
    if orgsolicitante_val != "All":
        selected = selected[selected.nomeorgaosolicitante.str.contains(orgsolicitante_val, regex=False, na=False)]
    if noshow_val != "All":
        selected = selected[selected.noshow.str.contains(noshow_val, regex=False, na=False)]
    if remarc_val != "All":
        selected = selected[selected.remarcado.str.contains(remarc_val, regex=False, na=False)]
    if bilhete_val != "All":
        selected = selected[selected.situacaobilhete.str.contains(bilhete_val, regex=False, na=False)]
    return selected


def update():
    df = select_viagens()
    x_name = axis_map[x_axis.value]
    y_name = axis_map[y_axis.value]

    p.xaxis.axis_label = x_axis.value
    p.yaxis.axis_label = y_axis.value
    p.title.text = f"{len(df)} viagens selecionadas"

    source.data = dict(
        x=df[x_name],
        y=df[y_name],
        nomeorgaosuperior=df["nomeorgaosuperior"],
        year=df["dataembarque"],
        nomeorgaosolicitante=df["nomeorgaosolicitante"],
        classetarifaria=df["classetarifaria"],
        valortarifacomercial=df["valortarifacomercial"],
        situacaobilhete=df["situacaobilhete"],
        companhiaaerea=df["companhiaaerea"],
    )


controls = [nomeorg, aerea, min_date, max_date, orgsolicitante, noshow, remarc, bilhete, x_axis, y_axis]
for control in controls:
    control.on_change("value", lambda attr, old, new: update())

inputs = column(*controls, width=320, height=1000)
inputs.sizing_mode = "fixed"
l = layout(
    [
        [desc],
        [inputs, p],
    ],
    sizing_mode="scale_both",
)

update()

curdoc().add_root(l)
curdoc().title = "Viagens a Serviço do Governo"