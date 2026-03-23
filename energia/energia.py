from pathlib import Path
import unicodedata

import pandas as pd


ARQUIVO_EXCEL = Path(__file__).with_name("energia.xlsx")
ARQUIVO_MAPA = Path(__file__).with_name("mapa_distribuidora_estado.csv")
ARQUIVO_CSV = Path(__file__).with_name("preco_medio_te_tusd_estado_subgrupo_ano.csv")
COLUNA_DATA = "In\u00edcio Vig\u00eancia"
COLUNA_SUBGRUPO = "Subgrupo"
COLUNAS_PRECO = ["TUSD", "TE"]


def reparar_mojibake(texto):
    if not isinstance(texto, str):
        return texto

    if not any(marca in texto for marca in ("\u00c3", "\u00c2", "\ufffd")):
        return texto

    try:
        return texto.encode("latin1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return texto


def normalizar_texto(valor):
    if pd.isna(valor):
        return ""

    texto = reparar_mojibake(str(valor).strip())
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(caractere for caractere in texto if not unicodedata.combining(caractere))
    return " ".join(texto.upper().split())


def converter_coluna_data(serie):
    serie_sem_nulos = serie.dropna()

    if serie_sem_nulos.empty:
        return pd.to_datetime(serie, errors="coerce")

    if pd.api.types.is_numeric_dtype(serie):
        return pd.to_datetime(serie, unit="D", origin="1899-12-30", errors="coerce")

    return pd.to_datetime(serie, errors="coerce")


def carregar_excel_em_dataframe(caminho_arquivo=ARQUIVO_EXCEL):
    caminho_arquivo = Path(caminho_arquivo)

    if not caminho_arquivo.exists():
        raise FileNotFoundError(f"Arquivo nao encontrado: {caminho_arquivo}")

    return pd.read_excel(caminho_arquivo)


def carregar_mapa_distribuidora_estado(caminho_arquivo=ARQUIVO_MAPA):
    caminho_arquivo = Path(caminho_arquivo)

    if not caminho_arquivo.exists():
        raise FileNotFoundError(f"Arquivo nao encontrado: {caminho_arquivo}")

    mapa = pd.read_csv(caminho_arquivo, encoding="utf-8-sig")
    mapa["SIGLA_CHAVE"] = mapa["SIGLA_PLANILHA"].map(normalizar_texto)

    duplicadas = mapa[mapa["SIGLA_CHAVE"].duplicated(keep=False)]
    if not duplicadas.empty:
        siglas = sorted(duplicadas["SIGLA_PLANILHA"].unique())
        raise ValueError(f"Siglas duplicadas no mapa auxiliar: {siglas}")

    return mapa


def adicionar_estado_por_distribuidora(
    df, caminho_mapa=ARQUIVO_MAPA, explodir_multiplos_estados=True
):
    dataframe = df.copy()
    mapa = carregar_mapa_distribuidora_estado(caminho_mapa)

    dataframe["SIGLA_CHAVE"] = dataframe["Sigla"].map(normalizar_texto)

    colunas_mapa = [
        "SIGLA_CHAVE",
        "SIGLA_OFICIAL",
        "ESTADOS",
        "FONTE",
        "CONFIANCA",
        "OBSERVACAO",
    ]
    dataframe = dataframe.merge(
        mapa[colunas_mapa],
        on="SIGLA_CHAVE",
        how="left",
        validate="m:1",
    )

    faltantes = sorted(dataframe.loc[dataframe["ESTADOS"].isna(), "Sigla"].drop_duplicates())
    if faltantes:
        raise ValueError(f"Distribuidoras sem estado mapeado: {faltantes}")

    if explodir_multiplos_estados:
        dataframe["ESTADO"] = dataframe["ESTADOS"].map(lambda valor: valor.split("|"))
        dataframe = dataframe.explode("ESTADO", ignore_index=True)

    return dataframe.drop(columns=["SIGLA_CHAVE"])


def calcular_preco_medio_te_tusd_por_estado_subgrupo_e_ano(df):
    dataframe = adicionar_estado_por_distribuidora(df)
    dataframe[COLUNA_DATA] = converter_coluna_data(dataframe[COLUNA_DATA])

    for coluna in COLUNAS_PRECO:
        dataframe[coluna] = pd.to_numeric(dataframe[coluna], errors="coerce")

    dataframe["ANO"] = dataframe[COLUNA_DATA].dt.year
    dataframe = dataframe.dropna(subset=["ESTADO", COLUNA_SUBGRUPO, "ANO", "TUSD", "TE"])
    dataframe = dataframe[dataframe["ANO"] >= 2013]

    resultado = (
        dataframe.groupby(["ESTADO", COLUNA_SUBGRUPO, "ANO"], as_index=False)[COLUNAS_PRECO]
        .mean()
        .sort_values(["ESTADO", COLUNA_SUBGRUPO, "ANO"])
        .reset_index(drop=True)
    )

    for coluna in COLUNAS_PRECO:
        resultado[coluna] = resultado[coluna].round(2)

    return resultado


def salvar_dataframe_em_csv(df, caminho_arquivo=ARQUIVO_CSV):
    caminho_arquivo = Path(caminho_arquivo)
    df.to_csv(caminho_arquivo, index=False, encoding="utf-8-sig", sep=";")
    return caminho_arquivo


if __name__ == "__main__":
    df = carregar_excel_em_dataframe()
    resultado = calcular_preco_medio_te_tusd_por_estado_subgrupo_e_ano(df)
    caminho_csv = salvar_dataframe_em_csv(resultado)
    print(f"CSV salvo em: {caminho_csv}")
