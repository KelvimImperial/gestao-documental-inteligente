# Gestão Documental com Machine Learning

Organiza documentos automaticamente: o programa lê o texto de cada ficheiro, classifica-o numa categoria (por exemplo, Faturas, Contratos, Relatórios) com **scikit-learn** e move-o para uma estrutura de pastas por categoria e data:

```
organizados/
├── Faturas/
│   └── 2025/
│       └── 03/
│           └── documento_01.md
├── Contratos/
│   └── 2024/
│       └── 12/
│           └── documento_07.docx
└── Nao_classificados/
```

## Funcionalidades

- Lê ficheiros `.txt`, `.md`, `.pdf` e `.docx`.
- Classifica com **TF-IDF + regressão logística**.
- Organiza em `Categoria/AAAA/MM/`, usando a data de modificação do ficheiro.
- Mostra a **confiança** de cada decisão.
- Envia os casos duvidosos (confiança abaixo do limiar) para `Nao_classificados`.
- **Modo simulação** por defeito: nada é movido sem `--executar`.
- Não sobrescreve ficheiros com o mesmo nome (acrescenta `_1`, `_2`, ...).
- Gera um relatório CSV de cada execução real.

## Requisitos

- Python 3.9 ou superior

```bash
pip install scikit-learn joblib pypdf python-docx
```

## Como funciona

1. **Treino:** o programa aprende com exemplos já separados por categoria. O nome de cada subpasta é o nome da categoria.
2. **Classificação:** para cada documento novo, o modelo calcula a probabilidade de pertencer a cada categoria e escolhe a mais provável.
3. **Organização:** o documento é movido para `Categoria/AAAA/MM/`.

O treino só é necessário na primeira vez (ou quando quiseres melhorar o modelo). O modelo fica guardado em `modelo_documentos.joblib`.

## Utilização

### 1. Preparar os exemplos de treino

Cria uma pasta com uma subpasta por categoria e coloca em cada uma exemplos reais (o ideal são 10 a 20 ou mais por categoria):

```
exemplos/
├── Faturas/
├── Contratos/
└── Relatorios/
```

### 2. Treinar

```bash
python main.py treinar exemplos
```

Resultado esperado:

```
Precisão estimada: 100%
Modelo treinado com 24 documentos e guardado em modelo_documentos.joblib
```

### 3. Simular a organização (não move nada)

```bash
python main.py organizar pasta_origem pasta_destino
```

Cada linha mostra o destino e a confiança:

```
documento_01.md  ->  Faturas/2025/03/documento_01.md   (confiança 96%)
```

### 4. Organizar de verdade

```bash
python main.py organizar pasta_origem pasta_destino --executar
```

### Opções

| Opção | Descrição |
|---|---|
| `--executar` | Move os ficheiros e grava o relatório CSV. Sem esta opção, é só simulação. |
| `--limiar 0.7` | Confiança mínima (0 a 1). Abaixo disto o documento vai para `Nao_classificados`. Por defeito: `0.5`. |

## Testar com o pacote de exemplo

O ficheiro `documentos_teste.zip` traz 24 documentos de treino e 12 documentos novos, em vários formatos.

```bash
python main.py treinar pacote_teste/exemplos
python main.py organizar pacote_teste/novos_documentos organizados
python main.py organizar pacote_teste/novos_documentos organizados --executar
```

Resultado esperado: `documento_01` a `04` em **Faturas**, `05` a `08` em **Contratos** e `09` a `12` em **Relatorios**.

Como o `--executar` move os ficheiros, extrai o zip de novo para repetir o teste.

## Boas práticas e cuidados

- **Faz sempre a simulação primeiro** e confere se as decisões fazem sentido.
- **Faz uma cópia de segurança** dos documentos antes da primeira execução real.
- **Não uses a pasta de destino dentro da pasta de origem**, para o programa não reprocessar ficheiros já organizados.
- Corre o `treinar` e o `organizar` a partir da **mesma pasta**, para o programa encontrar o `modelo_documentos.joblib`.
- Se mudares de classificador ou de categorias, volta a treinar.

## Limitações

- PDFs digitalizados (só imagem) não têm texto extraível e vão para `Nao_classificados`. Seria preciso OCR (por exemplo, `pytesseract`).
- A qualidade depende da quantidade e da variedade dos exemplos de treino.
- A data usada é a de **modificação** do ficheiro, que pode mudar ao copiar ficheiros entre computadores.

## Ideias para evoluir

- OCR para documentos digitalizados.
- Extração de dados (valor, data, NIF) para uma folha de Excel.
- Vigiar uma pasta e organizar automaticamente o que chega.
- Etiquetar e indexar os documentos, em vez de os mover.

## Tecnologias

Python · scikit-learn · TF-IDF · Regressão logística · pypdf · python-docx · joblib# gestao-documental-inteligente
