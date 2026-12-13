import io
import os
import matplotlib.pyplot as plt
import numpy as np


def carregar_dados_lqr(caminho_arquivo):
    """Lê um arquivo .txt exportado do Simulink com 4 colunas:
    Tempo, w, Ia, Va.
    """
    with open(caminho_arquivo, "r", encoding="utf-8") as f:
        conteudo = f.read().replace(",", ".")
    dados = np.loadtxt(io.StringIO(conteudo), skiprows=1)
    tempo = dados[:, 0]
    w = dados[:, 1]
    ia = dados[:, 2]
    va = dados[:, 3]
    return tempo, w, ia, va


# 1. Caminho do arquivo de entrada e pasta de saída
arquivo_lqr = r"C:\Code\26.2\Controle\Tabelas\LQR.txt"
pasta_saida = r"C:\Code\26.2\Controle\Graficos"
os.makedirs(pasta_saida, exist_ok=True)

referencia_w = 30.0  # Referência de velocidade utilizada no ensaio LQR

tempo, w, ia, va = carregar_dados_lqr(arquivo_lqr)

# 2. Configuração e geração dos 3 gráficos (Velocidade, Corrente e Tensão)
plt.rcParams.update({"font.size": 11})

series = [
    (
        w,
        r"Velocidade $\omega(t)$",
        r"Velocidade angular $\omega$ (rad/s)",
        "Velocidade_LQR.png",
    ),
    (
        ia,
        r"Corrente $I_a(t)$",
        r"Corrente de armadura $I_a$ (A)",
        "Corrente_LQR.png",
    ),
    (
        va,
        r"Tensão de armadura $V_a(t)$",
        r"Tensão de armadura $V_a$ (V)",
        "Tensao_LQR.png",
    ),
]

t_limite = tempo[-1] - 80 if tempo[-1] > 80 else tempo[-1]

for i, (dados, label_curva, ylabel, nome_arquivo) in enumerate(series):
    fig, ax = plt.subplots(figsize=(8, 4.2))

    ax.plot(
        tempo,
        dados,
        linewidth=2.4,
        color="#1f77b4",
        linestyle="-",
        label=label_curva,
    )

    # Linha de referência no gráfico de velocidade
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
    ax.set_xlim(left=0, right=t_limite)
    ax.grid(True, linestyle="--", alpha=0.6)
    ax.legend(loc="best", frameon=True)

    plt.tight_layout()

    caminho_salvar = os.path.join(pasta_saida, nome_arquivo)
    plt.savefig(caminho_salvar, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Salvo: {caminho_salvar}")