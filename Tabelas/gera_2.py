import io
import matplotlib.pyplot as plt
import numpy as np


def carregar_dados_simulink(caminho_arquivo):
    """Lê um arquivo .txt exportado do Simulink completo (desde t = 0) tratando vírgulas decimais."""
    with open(caminho_arquivo, "r", encoding="utf-8") as f:
        conteudo = f.read().replace(",", ".")
    dados = np.loadtxt(io.StringIO(conteudo), skiprows=1)
    tempo = dados[:, 0]
    tensao = dados[:, 1]
    return tempo, tensao


# 1. Caminhos dos três arquivos
arquivo_1 = r"C:\Code\26.2\Controle\Tabelas\V_PI_D.txt"
arquivo_2 = r"C:\Code\26.2\Controle\Tabelas\V_I_PD.txt"
arquivo_3 = r"C:\Code\26.2\Controle\Tabelas\V_Zicols.txt"

tempo_1, v_1 = carregar_dados_simulink(arquivo_1)
tempo_2, v_2 = carregar_dados_simulink(arquivo_2)
tempo_3, v_3 = carregar_dados_simulink(arquivo_3)

# 2. Configuração visual do gráfico comparativo (padrão relatório)
plt.rcParams.update({"font.size": 11})
fig, ax = plt.subplots(figsize=(8, 4.2))

ax.plot(
    tempo_1,
    v_1,
    linewidth=2.2,
    color="#1f77b4",
    linestyle="-",
    label="PI-D",
)
ax.plot(
    tempo_2,
    v_2,
    linewidth=2.2,
    color="#d62728",
    linestyle="--",
    label="I-PD",
)
ax.plot(
    tempo_3,
    v_3,
    linewidth=2.2,
    color="#FFA500",
    linestyle="-.",
    label="Ziegler-Nichols",
)

# 3. Limitação do eixo Y (ajustada pelos picos de PI-D e I-PD para não esmagar o gráfico)
limite_y_sup = max(np.max(v_1), np.max(v_2)) * 1.15
limite_y_inf = min(0.0, np.min(v_1), np.min(v_2), np.min(v_3)) * 1.15

t_final = max(tempo_1[-1], tempo_2[-1], tempo_3[-1])
ax.set_xlabel("Tempo (s)", fontsize=11)
ax.set_ylabel(r"Tensão de armadura $V_a$ (V)", fontsize=11)
ax.set_xlim(left=0, right=t_final)
ax.set_ylim(bottom=limite_y_inf, top=limite_y_sup)

# 4. Anotação automática caso Ziegler-Nichols ultrapasse o teto do gráfico
pico_zn = np.max(v_3)
if pico_zn > limite_y_sup:
    t_pico = tempo_3[np.argmax(v_3)]
    ax.annotate(
        f"Pico inicial ZN: {pico_zn:.0f} V",
        xy=(t_pico, limite_y_sup),
        xytext=(t_final * 0.14, limite_y_sup * 0.86),
        arrowprops=dict(arrowstyle="->", color="#cc8400", lw=1.3),
        fontsize=9.5,
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#FFA500", alpha=0.95),
    )

# Grade discreta e legenda
ax.grid(True, linestyle="--", alpha=0.6)
ax.legend(loc="best", frameon=True)

plt.tight_layout()

# Opcional: descomente para salvar direto na pasta do LaTeX
# plt.savefig("Images/Grafics/Comparacao_Tensao_PID.png", dpi=300, bbox_inches="tight")

plt.show()