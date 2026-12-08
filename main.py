
import argparse
import csv
import shutil
from datetime import datetime
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression

MODELO = "modelo_documentos.joblib"
EXTENSOES = {".txt", ".md", ".pdf", ".docx"}


def extrair_texto(caminho: Path) -> str:
    ext = caminho.suffix.lower()
    try:
        if ext in {".txt", ".md"}:
            return caminho.read_text(encoding="utf-8", errors="ignore")
        if ext == ".pdf":
            from pypdf import PdfReader
            leitor = PdfReader(str(caminho))
            return " ".join((p.extract_text() or "") for p in leitor.pages[:10])
        if ext == ".docx":
            from docx import Document
            return " ".join(p.text for p in Document(str(caminho)).paragraphs)
    except Exception as e:
        print(f"  [aviso] não consegui ler {caminho.name}: {e}")
    return ""


def data_do_ficheiro(caminho: Path) -> datetime:
    return datetime.fromtimestamp(caminho.stat().st_mtime)


def treinar(pasta_exemplos: str):
    textos, categorias = [], []
    for pasta_cat in Path(pasta_exemplos).iterdir():
        if not pasta_cat.is_dir():
            continue
        for f in pasta_cat.rglob("*"):
            if f.suffix.lower() in EXTENSOES:
                t = extrair_texto(f)
                if t.strip():
                    textos.append(t)
                    categorias.append(pasta_cat.name)

    if len(set(categorias)) < 2:
        raise SystemExit("Preciso de pelo menos 2 categorias com exemplos.")

    modelo = make_pipeline(
        TfidfVectorizer(sublinear_tf=True, ngram_range=(1, 2), max_features=50000),
        LogisticRegression(C=10, max_iter=1000),
    )
    try:
        pontuacao = cross_val_score(modelo, textos, categorias, cv=3).mean()
        print(f"Precisão estimada: {pontuacao:.0%}")
    except ValueError:
        print("Poucos exemplos para avaliar a precisão (junta mais).")

    modelo.fit(textos, categorias)
    joblib.dump(modelo, MODELO)
    print(f"Modelo treinado com {len(textos)} documentos e guardado em {MODELO}")


def organizar(origem: str, destino: str, executar: bool, limiar: float):
    modelo = joblib.load(MODELO)
    destino = Path(destino)
    registo = []

    for f in sorted(Path(origem).rglob("*")):
        if not f.is_file() or f.suffix.lower() not in EXTENSOES:
            continue
        texto = extrair_texto(f)
        confianca = 0.0
        categoria = "Nao_classificados"
        if texto.strip():
            probs = modelo.predict_proba([texto])[0]
            melhor = probs.argmax()
            confianca = float(probs[melhor])
            if confianca >= limiar:
                categoria = modelo.classes_[melhor]

        d = data_do_ficheiro(f)
        pasta_final = destino / categoria / f"{d:%Y}" / f"{d:%m}"
        alvo = pasta_final / f.name

        n = 1
        while alvo.exists():
            alvo = pasta_final / f"{f.stem}_{n}{f.suffix}"
            n += 1

        print(f"{f.name}  ->  {alvo.relative_to(destino)}   (confiança {confianca:.0%})")
        registo.append([str(f), str(alvo), categoria, f"{confianca:.2f}"])
        if executar:
            pasta_final.mkdir(parents=True, exist_ok=True)
            shutil.move(str(f), str(alvo))

    if executar and registo:
        destino.mkdir(parents=True, exist_ok=True)
        nome = destino / f"relatorio_{datetime.now():%Y%m%d_%H%M%S}.csv"
        with open(nome, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["origem", "destino", "categoria", "confianca"])
            w.writerows(registo)
        print(f"\nRelatório guardado em {nome}")
    elif not executar:
        print("\nSimulação. Usa --executar para mover os ficheiros de verdade.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)

    t = sub.add_parser("treinar")
    t.add_argument("pasta_exemplos")

    o = sub.add_parser("organizar")
    o.add_argument("origem")
    o.add_argument("destino")
    o.add_argument("--executar", action="store_true")
    o.add_argument("--limiar", type=float, default=0.5,
                   help="confiança mínima (0 a 1); abaixo disto vai para Nao_classificados")

    a = p.parse_args()
    if a.cmd == "treinar":
        treinar(a.pasta_exemplos)
    else:
        organizar(a.origem, a.destino, a.executar, a.limiar)
