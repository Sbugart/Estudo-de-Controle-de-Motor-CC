import io
import os
import matplotlib.pyplot as plt
import numpy as np


def carregar_dados_simulink(caminho_arquivo):
    """Lê um arquivo .txt exportado do Simulink com 5 colunas:
    Tempo, W, V_a, V_ctrl, V_integrador.
    """
    with open(caminho_arquivo, "r", encoding="utf-8") as f:
        conteudo = f.read().replace(",", ".")
    dados = np.loadtxt(io.StringIO(conteudo), skiprows=1)
    tempo = dados[:, 0]
    w = dados[:, 1]
    va = dados[:, 2]
    v_ctrl = dados[:, 3]
    v_int = dados[:, 4]
    return tempo, w, va, v_ctrl, v_int


# 1. Caminhos dos dois arquivos de entrada
arquivo_windup = r"C:\Code\26.2\Controle\Tabelas\WindUp.txt"
arquivo_anti = r"C:\Code\26.2\Controle\Tabelas\Anti_WindUp.txt"

# Pasta onde as 4 imagens serão salvas
pasta_saida = r"C:\Code\26.2\Controle\Graficos"
os.makedirs(pasta_saida, exist_ok=True)

# Valor da referência utilizada na simulação (ajuste conforme o seu ensaio)
referencia_w = 300.0

t_wu, w_wu, va_wu, vctrl_wu, vint_wu = carregar_dados_simulink(arquivo_windup)
t_aw, w_aw, va_aw, vctrl_aw, vint_aw = carregar_dados_simulink(arquivo_anti)

# 2. Configuração e geração dos 4 gráficos individuais
plt.rcParams.update({"font.size": 11})

series = [
    (w_wu, w_aw, r"Velocidade angular $\omega$ (rad/s)", "Windup_1_Velocidade.png"),
    (va_wu, va_aw, r"Tensão na armadura $V_a$ (V)", "Windup_2_Tensao_Armadura.png"),
    (vctrl_wu, vctrl_aw, r"Sinal de controle $V_{\mathrm{ctrl}}$ (V)", "Windup_3_Sinal_Controle.png"),
    (vint_wu, vint_aw, r"Parcela integral $V_{\mathrm{int}}$ (V)", "Windup_4_Parcela_Integral.png"),
]

t_final = max(t_wu[-1], t_aw[-1])

for i, (dados_wu, dados_aw, ylabel, nome_arquivo) in enumerate(series):
    fig, ax = plt.subplots(figsize=(8, 4.2))

    ax.plot(
        t_wu,
        dados_wu,
        linewidth=2.2,
        color="#d62728",
        linestyle="--",
        label="Com Wind-up",
    )
    ax.plot(
        t_aw,
        dados_aw,
        linewidth=2.2,
        color="#1f77b4",
        linestyle="-",
        label="Com Anti-Windup",
    )

    # Linhas de referência auxiliares e ajuste de escala para V_ctrl
    if i == 0:
        ax.axhline(
            referencia_w,
            color="gray",
            linestyle=":",
            linewidth=1.5,
            label=f"Referência ({referencia_w:g} rad/s)",
        )
    elif i == 1:
        ax.axhline(
            250.0,
            color="black",
            linestyle=":",
            linewidth=1.5,
            label="Limite de saturação (250 V)",
        )
    elif i == 2:
        ax.axhline(
            250.0,
            color="black",
            linestyle=":",
            linewidth=1.5,
            label="Limite de saturação (250 V)",
        )

        # Calcula o teto ignorando os primeiros 0,1 s (onde ocorre o pico derivativo)
        max_apos_pico = max(
            np.max(dados_wu[t_wu > 0.1]),
            np.max(dados_aw[t_aw > 0.1]),
            300.0,
        )
        limite_y_sup = max_apos_pico * 1.15
        limite_y_inf = min(0.0, np.min(dados_wu), np.min(dados_aw)) * 1.15
        ax.set_ylim(bottom=limite_y_inf, top=limite_y_sup)

        # Anota o valor real do pico inicial caso ultrapasse o teto
        pico_max = max(np.max(dados_wu), np.max(dados_aw))
        if pico_max > limite_y_sup:
            t_pico = t_wu[np.argmax(dados_wu)]
            ax.annotate(
                f"Pico inicial: {pico_max:.0f} V",
                xy=(t_pico, limite_y_sup),
                xytext=(t_final * 0.14, limite_y_sup * 0.86),
                arrowprops=dict(arrowstyle="->", color="black", lw=1.2),
                fontsize=9.5,
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="gray", alpha=0.95),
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