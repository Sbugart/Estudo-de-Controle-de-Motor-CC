import io
import os
import matplotlib.pyplot as plt
import numpy as np


def carregar_dados_simulink(caminho_arquivo):
    """Lê um arquivo .txt exportado do Simulink com colunas: Tempo (0), W (1) e Va (2)."""
    with open(caminho_arquivo, "r", encoding="utf-8") as f:
        conteudo = f.read().replace(",", ".")
    dados = np.loadtxt(io.StringIO(conteudo), skiprows=1)
    tempo = dados[:, 0]
    w = dados[:, 1]
    va = dados[:, 2]
    return tempo, w, va


# 1. Configuração dos caminhos e estilo de cada controlador
pasta_tabelas = r"C:\Code\26.2\Controle\Tabelas\Conclusao"
pasta_saida = r"C:\Code\26.2\Controle\Graficos"
os.makedirs(pasta_saida, exist_ok=True)

controladores = [
    {"arquivo": "Zicols.txt",      "label": "PID (Ziegler-Nichols)", "cor": "#ff7f0e", "estilo": "-."},
    {"arquivo": "ITAE.txt",        "label": "PID (ITAE Mínimo)",     "cor": "#9467bd", "estilo": "--"},
    {"arquivo": "PI_D.txt",        "label": "PI-D",                  "cor": "#1f77b4", "estilo": "-"},
    {"arquivo": "I_PD.txt",        "label": "I-PD",                  "cor": "#d62728", "estilo": "--"},
    {"arquivo": "Anti_Windup.txt", "label": "PID + Anti-Windup",     "cor": "#8c564b", "estilo": ":"},
    {"arquivo": "Interno.txt",     "label": "Modelo Interno (IMC)",  "cor": "#17becf", "estilo": "-"},
    {"arquivo": "Direto.txt",      "label": "Síntese Direta",        "cor": "#e377c2", "estilo": "--"},
    {"arquivo": "Cascata.txt",     "label": "Cascata (P + PI)",      "cor": "#2ca02c", "estilo": "-."},
    {"arquivo": "LQR.txt",         "label": "LQR",                   "cor": "#FFD700", "estilo": "-"}
]

dados_carregados = []
for ctrl in controladores:
    caminho = os.path.join(pasta_tabelas, ctrl["arquivo"])
    t, w, va = carregar_dados_simulink(caminho)
    dados_carregados.append({**ctrl, "t": t, "w": w, "va": va})

t_final = 8.0 #max(item["t"][-1] for item in dados_carregados)
referencia_w = 30.0  # Ajuste se o degrau usado nos testes foi diferente

plt.rcParams.update({"font.size": 10.5})

# ==============================================================================
# GRÁFICO 1: VELOCIDADE ANGULAR (w)
# ==============================================================================
fig1, ax1 = plt.subplots(figsize=(9, 4.8))

for item in dados_carregados:
    ax1.plot(
        item["t"],
        item["w"],
        linewidth=2.0,
        color=item["cor"],
        linestyle=item["estilo"],
        label=item["label"],
    )

ax1.axhline(
    referencia_w,
    color="gray",
    linestyle=":",
    linewidth=1.4,
    label=f"Referência ({referencia_w:g} rad/s)",
)

ax1.set_xlabel("Tempo (s)", fontsize=11)
ax1.set_ylabel(r"Velocidade angular $\omega$ (rad/s)", fontsize=11)
ax1.set_xlim(left=0, right=t_final)
ax1.set_ylim(bottom=0)
ax1.grid(True, linestyle="--", alpha=0.6)
ax1.legend(loc="lower right", ncol=2, frameon=True, fontsize=9)

plt.tight_layout()
caminho_w = os.path.join(pasta_saida, "Comparacao_Geral_Velocidade.png")
plt.savefig(caminho_w, dpi=300, bbox_inches="tight")
plt.show()

# ==============================================================================
# GRÁFICO 2: TENSÃO DE ARMADURA (Va) COM CORTE DE PICO INICIAL
# ==============================================================================
fig2, ax2 = plt.subplots(figsize=(9, 4.8))

for item in dados_carregados:
    ax2.plot(
        item["t"],
        item["va"],
        linewidth=2.0,
        color=item["cor"],
        linestyle=item["estilo"],
        label=item["label"],
    )

# Calcula teto do eixo Y ignorando o derivative kick dos primeiros 0,15 s
picos_operacao = []
picos_negativos = []
for item in dados_carregados:
    mascara_pos_pico = item["t"] > 0.15
    if np.any(mascara_pos_pico):
        picos_operacao.append(np.max(item["va"][mascara_pos_pico]))
    picos_negativos.append(np.min(item["va"]))

limite_y_sup = max(picos_operacao) * 1.18
limite_y_inf = min(0.0, min(picos_negativos)) * 1.15

ax2.set_xlabel("Tempo (s)", fontsize=11)
ax2.set_ylabel(r"Tensão de armadura $V_a$ (V)", fontsize=11)
ax2.set_xlim(left=0, right=t_final)
ax2.set_ylim(bottom=limite_y_inf, top=limite_y_sup)

# Lista na anotação quais controladores ultrapassaram o teto no instante inicial
estourados = []
for item in dados_carregados:
    pico_real = np.max(item["va"])
    if pico_real > limite_y_sup:
        estourados.append(f"{item['label']}: {pico_real:.0f} V")

if estourados:
    texto_anotacao = "Picos iniciais (t < 0,15 s):\n" + "\n".join(estourados)
    ax2.annotate(
        texto_anotacao,
        xy=(0.02, limite_y_sup),
        xytext=(t_final * 0.12, limite_y_sup * 0.72),
        arrowprops=dict(arrowstyle="->", color="black", lw=1.2),
        fontsize=8.8,
        bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="gray", alpha=0.95),
    )

ax2.grid(True, linestyle="--", alpha=0.6)
ax2.legend(loc="lower right", ncol=2, frameon=True, fontsize=9)

plt.tight_layout()
caminho_va = os.path.join(pasta_saida, "Comparacao_Geral_Tensao.png")
plt.savefig(caminho_va, dpi=300, bbox_inches="tight")
plt.show()