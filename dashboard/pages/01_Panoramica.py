import pandas as pd
import plotly.express as px
import streamlit as st
from sources import YEARS, fmt_num, fmt_pct, load_mart

st.title("🏛️ Gazzetta Ufficiale — Panoramica")
st.caption(
    "Tutti gli atti pubblicati nelle 7 serie. `codice_genere` separa i "
    "**normativi** (codici `AAGG######`, gli unici che Normattiva indicizza) "
    "dal resto: avvisi, concorsi, sentenze, notifiche."
)

year = st.selectbox("Anno", YEARS, index=len(YEARS) - 1)

df_serie_genere = load_mart("mart_atti_per_serie_giorno_genere", year)
df_normativi = load_mart("mart_normativi", year)
df_enti_mart = load_mart("mart_atti_per_ente", year)
df_sezioni = load_mart("mart_sezioni", year)

kpi = {
    "atti": int(df_serie_genere["atti"].sum()) if not df_serie_genere.empty else 0,
    "normativi": int(
        df_serie_genere.loc[df_serie_genere["codice_genere"] == "G", "atti"].sum()
    ),
    "con_urn": int(
        df_normativi["urn_normattiva"].fillna("").astype(str).ne("").sum()
    ) if not df_normativi.empty else 0,
    "serie": int(df_serie_genere["serie"].nunique()) if not df_serie_genere.empty else 0,
    "enti": int(df_enti_mart["ente"].nunique()) if not df_enti_mart.empty else 0,
    "sezioni": int(df_sezioni["sezione"].nunique()) if not df_sezioni.empty else 0,
}

k1, k2, k3, k4 = st.columns(4)
k1.metric("Atti pubblicati", fmt_num(kpi["atti"]))
k2.metric("Atti normativi", fmt_num(kpi["normativi"]))
k3.metric("Con URN Normattiva", fmt_pct(100 * kpi["con_urn"] / kpi["normativi"] if kpi["normativi"] else 0))
k4.metric("Serie", fmt_num(kpi["serie"]))

st.divider()

df_serie = (
    df_serie_genere.groupby(["serie", "codice_genere"], as_index=False)["atti"]
    .sum()
    .sort_values("atti", ascending=False)
)
fig = px.bar(
    df_serie,
    x="serie",
    y="atti",
    color="codice_genere",
    barmode="stack",
    labels={"serie": "", "atti": "atti", "codice_genere": ""},
    color_discrete_map={"G": "#6366f1", "A": "#4b5563"},
)
fig.update_layout(height=340, margin={"t": 10, "b": 10}, legend_title_text="")
st.subheader("Atti per serie")
st.plotly_chart(fig, width="stretch")

col_giorno, col_tipi = st.columns([2, 1])

with col_giorno:
    if df_serie_genere.empty:
        df_giorno = pd.DataFrame(columns=["data_pubblicazione", "normativi", "altri"])
    else:
        df_giorno = (
            df_serie_genere.pivot_table(
                index="data_pubblicazione",
                columns="codice_genere",
                values="atti",
                aggfunc="sum",
                fill_value=0,
            )
            .reset_index()
        )
        df_giorno["normativi"] = df_giorno["G"] if "G" in df_giorno.columns else 0
        df_giorno["altri"] = df_giorno["A"] if "A" in df_giorno.columns else 0
        df_giorno = df_giorno[["data_pubblicazione", "normativi", "altri"]].sort_values(
            "data_pubblicazione"
        )
    fig = px.line(
        df_giorno,
        x="data_pubblicazione",
        y=["normativi", "altri"],
        labels={"value": "atti", "variable": "", "data_pubblicazione": ""},
        color_discrete_sequence=["#6366f1", "#4b5563"],
    )
    fig.update_layout(height=320, margin={"t": 10, "b": 10}, legend_title_text="")
    st.subheader("Atti per giorno")
    st.plotly_chart(fig, width="stretch")

with col_tipi:
    if df_normativi.empty:
        df_tipi = pd.DataFrame(columns=["tipo_atto", "atti"])
    else:
        df_tipi = (
            df_normativi.groupby("tipo_atto", as_index=False)
            .size()
            .rename(columns={"size": "atti"})
            .sort_values("atti", ascending=False)
        )
    fig = px.bar(
        df_tipi.head(8),
        x="atti",
        y="tipo_atto",
        orientation="h",
        labels={"atti": "", "tipo_atto": ""},
    )
    fig.update_layout(height=320, margin={"t": 10, "b": 10})
    st.subheader("Normativi per tipo")
    st.plotly_chart(fig, width="stretch")

st.divider()

df_enti = (
    df_enti_mart.groupby("ente", as_index=False)["atti"]
    .sum()
    .sort_values("atti", ascending=False)
    .head(15)
)
st.subheader("Enti che pubblicano di più")
st.caption(
    "Solo le serie in cui l'ente è dichiarato dalla fonte (SG, S3, S4). "
    "Su P2 e S5 il campo della Gazzetta è una rubrica, quindi `ente` è NULL."
)
fig = px.bar(
    df_enti.iloc[::-1],
    x="atti",
    y="ente",
    orientation="h",
    labels={"atti": "", "ente": ""},
)
fig.update_layout(height=420, margin={"t": 10, "b": 10})
st.plotly_chart(fig, width="stretch")
