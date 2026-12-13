import io
import os
import matplotlib.pyplot as plt
import numpy as np


def carregar_dados_simulink(caminho_arquivo):
    """Lê um arquivo .txt exportado do Simulink com 3 colunas: Tempo, W, Ia."""
    with open(caminho_arquivo, "r", encoding="utf-8") as f:
        conteudo = f.read().replace(",", ".")
    dados = np.loadtxt(io.StringIO(conteudo), skiprows=1)
    tempo = dados[:, 0]
    w = dados[:, 1]
    ia = dados[:, 2]
    return tempo, w, ia


# 1. Caminhos dos três arquivos de entrada (ajuste os nomes se necessário)
arquivo_direto = r"C:\Code\26.2\Controle\Tabelas\W_direto.txt"
arquivo_interno = r"C:\Code\26.2\Controle\Tabelas\W_interno.txt"
arquivo_cascata = r"C:\Code\26.2\Controle\Tabelas\Cascata.txt"

# Pasta onde as imagens serão salvas
pasta_saida = r"C:\Code\26.2\Controle\Graficos"
os.makedirs(pasta_saida, exist_ok=True)

referencia_w = 30.0

t_dir, w_dir, ia_dir = carregar_dados_simulink(arquivo_direto)
t_int, w_int, ia_int = carregar_dados_simulink(arquivo_interno)
t_cas, w_cas, ia_cas = carregar_dados_simulink(arquivo_cascata)

# 2. Configuração e geração dos 2 gráficos comparativos (Velocidade e Corrente)
plt.rcParams.update({"font.size": 11})

series = [
    (w_dir, w_int, w_cas, r"Velocidade angular $\omega$ (rad/s)", "Comparacao_W_Freq.png"),
    (ia_dir, ia_int, ia_cas, r"Corrente de armadura $I_a$ (A)", "Comparacao_Ia_Freq.png"),
]

t_final = t_cas[-1]

for i, (dados_dir, dados_int, dados_cas, ylabel, nome_arquivo) in enumerate(series):
    fig, ax = plt.subplots(figsize=(8, 4.2))

    # Modelo Interno em linha sólida mais espessa (caso sobreponha com Síntese Direta)
    ax.plot(
        t_int,
        dados_int,
        linewidth=2.4,
        color="#1f77b4",
        linestyle="-",
        label="Modelo Interno (IMC)",
    )
    ax.plot(
        t_dir,
        dados_dir,
        linewidth=2.2,
        color="#d62728",
        linestyle="--",
        label="Síntese Direta",
    )
    ax.plot(
        t_cas,
        dados_cas,
        linewidth=2.2,
        color="#2ca02c",
        linestyle="-.",
        label="Controle em Cascata",
    )

    # Linha de referência apenas no gráfico de velocidade
    if i == 0:
        ax.axhline(
            referencia_w,
            color="gray",
            linestyle=":",
            linewidth=1.5,
            label=f"Referência ({referencia_w:g} rad/s)",
        )

    ax.set_xlabel("Tempo (s)", fontsize=11)
    ax.set_ylabel(ylabel, fontsize=11)
    ax.set_xlim(left=0, right=t_final)
    ax.grid(True, linestyle="--", alpha=0.6)
    ax.legend(loc="best", frameon=True)

    plt.tight_layout()

    caminho_salvar = os.path.join(pasta_saida, nome_arquivo)
    plt.savefig(caminho_salvar, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Salvo: {caminho_salvar}")