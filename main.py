import matplotlib.pyplot as plt
import numpy as np
import sympy as sp
import control as ct
import scipy.signal as signal

def get_Ft(cte):
    La = cte["La"]
    Ra = cte["Ra"]
    Jeq = cte["Jeq"]
    Beq = cte["Beq"]
    Ke = cte["Ke"]
    Kt = cte["Kt"]

    num = [Kt]
    den = [Jeq * La, Jeq * Ra + Beq * La, Beq * Ra + Kt * Ke]
    return signal.TransferFunction(num, den)

def plot_degrau(sys, degrau=1.0, t_max=20.0, titulo="Resposta ao Degrau"):
    t = np.linspace(0, t_max, 5000)
    t_out, y_out = signal.step(sys, T=t)
    y_scaled = y_out * degrau

    plt.figure(figsize=(8, 4.5))
    plt.plot(t_out, y_scaled, linewidth=2, label=f"Entrada degrau = {degrau} V")
    plt.xlabel("Tempo (s)")
    plt.ylabel("Velocidade angular ω (rad/s)")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.show()

def plot_Zicols(sys, degrau=1.0, t_max=20.0, titulo="Resposta ao Degrau", k_dc=4.884):
    t = np.linspace(0, t_max, 5000)
    y_ss = k_dc * degrau
    k_line = np.full_like(t, y_ss)

    t_out, y_out = signal.step(sys, T=t)
    y_scaled = y_out * degrau

    dydt = np.gradient(y_scaled, t_out)
    idx_max = int(np.argmax(dydt))

    t_i = t_out[idx_max]
    y_i = y_scaled[idx_max]
    a = dydt[idx_max]
    b = y_i - a * t_i

    y_line = a * t + b

    L = -b / a
    t_ss_reta = (y_ss - b) / a
    T = t_ss_reta - L

    plt.figure(figsize=(8, 4.5))
    plt.plot(t_out, y_scaled, linewidth=2, label=f"Entrada degrau = {degrau} V")
    plt.plot(t_out, k_line, linestyle="--", linewidth=1.8, label=f"Ganho DC escalado = {k_dc * degrau:.3f} rad/s")
    plt.plot(t, y_line, linestyle="dotted", linewidth=1.8,label=f"Reta tangente (L={L:.2f}s, T={T:.2f}s)")

    plt.scatter([t_i], [y_i], zorder=5, label=f"Inflexão ({t_i:.2f} s, {y_i:.2f} rad/s)")

    plt.ylim(0, y_ss * 1.15)
    plt.xlim(0, t_max)
    #plt.title(f"{titulo} ({degrau} V)")
    plt.xlabel("Tempo (s)")
    plt.ylabel("Velocidade angular ω (rad/s)")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.show()

    print(f"L = {L:.4f} s")
    print(f"T = {T:.4f} s")
    return L, T

def plot_LR_W_Cascata ():
    # 1. Planta em malha aberta G(s) = 4.20684 / (s + 1.38757)
    G = ct.tf([4.20684], [1.0, 1.38757])
    raizes, _ = ct.root_locus(G, kvect=np.linspace(0, 10, 500), plot=False)

    # 2. Configuração do gráfico
    plt.rcParams.update({"font.size": 11})
    fig, ax = plt.subplots(figsize=(8, 4.5))

    # Eixos Real e Imaginário
    ax.axhline(0, color="black", linewidth=0.9)
    ax.axvline(0, color="black", linewidth=0.9)

    # Ramo do LGR da planta
    ax.plot(raizes[:, 0].real, raizes[:, 0].imag, linewidth=2.2, color="#1f77b4", label="LGR da planta")

    # Polos (em 0 e -1.388) e zero genérico em -a (ilustrado em -3)
    ax.scatter([0, -1.38757], [0, 0], marker="x", s=95, linewidths=2.2, color="#d62728", zorder=5, label="Polos ($0$ e $-1{,}388$)")
    ax.scatter([-3.0], [0], marker="o", s=95, facecolors="none", edgecolors="#2ca02c", linewidths=2.2, zorder=5, label="Zero do PI ($-a$)")
    ax.text(-3.0, -0.35, r"$-a$", ha="center", fontsize=11, color="#2ca02c", fontweight="bold")

    # 3. Reta a 90° com o eixo real em -1
    ax.axvline(-1.0, color="gray", linestyle="--", linewidth=1.6, label=r"Reta $90^\circ$ ($\mathrm{Re}(s) = -1$)")

    # 4. Reta a 62,87° saindo da origem (2º quadrante)
    theta = np.deg2rad(62.87)
    x_reta = np.linspace(0, -2.5, 100)
    y_reta = -x_reta * np.tan(theta)
    ax.plot(x_reta, y_reta, color="#9467bd", linestyle="-.", linewidth=1.6, label=r"Reta $62{,}87^\circ$ ($M_p = 20\%$)")

    # Enquadramento e grade
    ax.set_xlim(-5.5, 1.0)
    ax.set_ylim(-1.0, 3.5)
    ax.set_xlabel(r"Eixo Real $\mathrm{Re}(s)$ ($\mathrm{s}^{-1}$)")
    ax.set_ylabel(r"Eixo Imaginário $\mathrm{Im}(s)$ ($\mathrm{rad/s}$)")
    ax.grid(True, linestyle="--", alpha=0.6)
    ax.legend(loc="upper left", frameon=True)

    plt.tight_layout()
    # plt.savefig("Images/Grafics/LGR_Projeto_PI.png", dpi=300, bbox_inches="tight")
    plt.show()

def get_State_Space(cte):
    La = cte["La"]
    Ra = cte["Ra"]
    Jeq = cte["Jeq"]
    Beq = cte["Beq"]
    Ke = cte["Ke"]
    Kt = cte["Kt"]

    A = np.array([
        [-Ra / La, -Ke / La],
        [Kt / Jeq, -Beq / Jeq],
    ], dtype=float)

    B = np.array([
        [1.0 / La],
        [0.0],
    ], dtype=float)

    C = np.array([[0.0, 1.0]], dtype=float)
    D = np.array([[0.0]], dtype=float)

    sys = signal.StateSpace(A,B,C,D)

    print("Matrizes do Espaço de Estados:")
    print("A =\n", sys.A)
    print("B =\n", sys.B)
    print("C =", sys.C)
    print("D =", sys.D)
    print("Polos (autovalores de A):", np.linalg.eigvals(sys.A))

    return sys

def analisar_polos_zeros(A, B, C, D):
    v = sp.Symbol("v")
    n = A.shape[0]

    vI = sp.Matrix(v * np.eye(n))
    vI_A = (vI - A)
    det_pol = sp.expand(vI_A.det())

    adj = vI_A.adjugate()
    num_pol = sp.expand(sp.Matrix(C) * adj * sp.Matrix(B))

    coeffs_den = [float(c) for c in sp.Poly(det_pol, v).all_coeffs()]
    polos = np.roots(coeffs_den)

    poly_num = sp.Poly(num_pol, v)
    if poly_num.degree() > 0:
        coeffs_num = [float(c) for c in poly_num.all_coeffs()]
        zeros = np.roots(coeffs_num)
    else:
        zeros = np.array([])

    return det_pol, num_pol, polos, zeros

def discretizar_e_comparar(sys_c, Ts=0.05, t_max=20.0):
    I = np.eye(sys_c.A.shape[0])
    
    # Aproximação de Euler explícito (Forward Euler)
    Ad = I + sys_c.A * Ts
    Bd = sys_c.B * Ts
    Cd = sys_c.C.copy()
    Dd = sys_c.D.copy()

    print(f"Matrizes Discretas - Euler (Ts = {Ts} s):")
    print("Ad =\n", Ad)
    print("Bd =\n", Bd)
    print("Polos discretos (autovalores de Ad):", np.linalg.eigvals(Ad))

    # Resposta contínua
    t_c = np.linspace(0, t_max, 5000)
    t_c, y_c = signal.step(sys_c, T=t_c)

    # Resposta discreta
    t_d = np.arange(0, t_max + Ts, Ts)
    _, y_d = signal.dstep((Ad, Bd, Cd, Dd, Ts), t=t_d)
    y_d = np.squeeze(y_d)

    _, y_c_nos_pontos = signal.step(sys_c, T=t_d)
    erro_max = np.max(np.abs(y_c_nos_pontos - y_d))
    print(f"Erro máximo absoluto (Ts = {Ts} s): {erro_max:.6f} rad/s\n")

    # Gráfico comparativo (contínuo vs escada discreta)
    plt.figure(figsize=(8, 4.5))
    plt.plot(t_c, y_c, linewidth=2, label="Contínuo")
    plt.step(t_d, y_d, where="post", linestyle="--", label=f"Discreto (Ts = {Ts} s)")
    #plt.title("Adequação da Discretização — Resposta ao Degrau")
    plt.xlabel("Tempo (s)")
    plt.ylabel("Velocidade angular ω (rad/s)")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.show()

    return Ad, Bd, Cd, Dd

def is_Controlable(ss_sys):
    A = ss_sys.A
    B = ss_sys.B
    n = A.shape[0]

    # Monta C = [B, A*B, ..., A^(n-1)*B] 
    blocos = [B]
    for _ in range(1, n):
        blocos.append(A @ blocos[-1])
    C_ctrb = np.hstack(blocos) 

    posto = np.linalg.matrix_rank(C_ctrb)
    posto_cheio = bool(posto == n)

    print("Matriz de Controlabilidade C =\n", C_ctrb)
    print(f"Posto de C = {posto} (esperado = {n}) -> Controlável? {posto_cheio}")
    return posto_cheio

def is_observable(ss_sys):
    A = ss_sys.A
    C = ss_sys.C
    n = A.shape[0]

    # Monta O = [C; C*A; ...; C*A^(n-1)] empilhando linhas
    blocos = [C]
    for _ in range(1, n):
        blocos.append(blocos[-1] @ A)
    O_obsv = np.vstack(blocos)  # Equivalente direto: ct.obsv(A, C)

    posto = np.linalg.matrix_rank(O_obsv)
    posto_cheio = bool(posto == n)

    print("Matriz de Observabilidade O =\n", O_obsv)
    print(f"Posto de O = {posto} (esperado = {n}) -> Observável? {posto_cheio}")
    return posto_cheio, O_obsv

def delta(A):
    # (s + 10) * (s + 8)
    # s^2 + 18s + 80
    I = np.eye(2)
    return A @ A + 18 * A + 80 * I

def get_observable(ss_sys, O_obs):
    S = np.array([[0.0], [1.0]])
    O_inv = np.linalg.inv(O_obs)
    K0 = delta(ss_sys.A) @ O_inv @ S
    print("Ko (Ackermann) = \n", K0)
    return K0 

def lqr(A, B, Q, R):
    # Retorna o ganho K, a solução de Riccati S e os autovalores em malha fechada E
    K, S, E = ct.lqr(A, B, Q, R)

    print("Ganho ótimo K:\n", K)
    print("Polos em malha fechada:\n", E)

    return K

def simular_lqr(ss_sys, Q, R, ref=300.0, t_max=5.0):
    A, B, C = ss_sys.A, ss_sys.B, ss_sys.C

    K, S, E = ct.lqr(A, B, Q, R)
    Acl = A - B @ K

    ganho_dc_mf = C @ np.linalg.inv(Acl) @ B
    Nbar = float(-1.0 / ganho_dc_mf[0, 0])

    print("Ganho ótimo K =", K)
    print(f"Pré-compensador Nbar = {Nbar:.6f}")
    print("Polos em malha fechada =", E)

    t = np.linspace(0, t_max, 2000)
    u_ref = np.full_like(t, ref)

    sys_mf = signal.StateSpace(Acl, B * Nbar, np.eye(2), np.zeros((2, 1)))
    t_out, _, x_out = signal.lsim(sys_mf, U=u_ref, T=t)

    ia = x_out[:, 0]
    w = x_out[:, 1]
    u_ctrl = Nbar * u_ref - (x_out @ K.T).flatten()

    fig, axs = plt.subplots(3, 1, figsize=(8, 7.5), sharex=True)

    axs[0].plot(t_out, w, linewidth=2, label="Velocidade ω(t)")
    axs[0].axhline(ref, linestyle="--", color="gray", label=f"Referência ({ref} rad/s)")
    axs[0].set_ylabel("ω (rad/s)")
    axs[0].set_title("Resposta em Malha Fechada — Controle LQR")
    axs[0].grid(True)
    axs[0].legend()

    axs[1].plot(t_out, ia, linewidth=2, color="tab:orange", label="Corrente ia(t)")
    axs[1].set_ylabel("ia (A)")
    axs[1].grid(True)
    axs[1].legend()

    axs[2].plot(t_out, u_ctrl, linewidth=2, color="tab:green", label="Tensão Va(t) = Nbar·r - K·x")
    axs[2].set_xlabel("Tempo (s)")
    axs[2].set_ylabel("Va (V)")
    axs[2].grid(True)
    axs[2].legend()

    plt.tight_layout()
    plt.show()

    return K, Nbar

def main():
    constantes = {
        "La": 2.6,
        "Ra": 0.6,
        "J": 0.0026,
        "b": 0.00676,
        "Jl": 0.05099,
        "bl": 0.0676,  
        "Ke": 0.011402,
        "Kt": 0.23077,
    }
    constantes["Jeq"] = constantes["J"] + constantes["Jl"]
    constantes["Beq"] = constantes["b"] + constantes["bl"]

    Gma = get_Ft(constantes)

    print(Gma)

    # Seção 0
    plot_degrau(Gma, degrau=1.0, t_max=20.0, titulo="Resposta ao Degrau (FT)")

    # Seção 1.1
    plot_Zicols(Gma, degrau=1.0, t_max=30.0, titulo="Ziegler-Nichols primeiro método")

    # Seção 2
    plot_LR_W_Cascata()

    # Seção 3

    #01
    ss_sys = get_State_Space(constantes)

    plot_degrau(ss_sys, degrau=1.0, t_max=20.0, titulo="Resposta ao Degrau (Espaço de Estados)")

    det_pol, num_pol, polos, zeros = analisar_polos_zeros(ss_sys.A, ss_sys.B, ss_sys.C, ss_sys.D)
    print("det(vI - A) =", det_pol)
    print("C * Adj(vI - A) * B =", num_pol)
    print("Polos:", polos)
    print("Zeros finitos:", zeros if len(zeros) > 0 else "Nenhum (zero no infinito)")

    #02
    Ts = 0.0229129
    ss_sys_discrete = discretizar_e_comparar(ss_sys, Ts, 20)
    ss_sys_discrete = discretizar_e_comparar(ss_sys, Ts * 10, 20)

    #03
    is_Controlable(ss_sys)
    Posto, Obser = is_observable(ss_sys)

    #04
    K0 = get_observable(ss_sys, Obser)

    #06
    Q = np.array([[1 / (1.0) ** 2, 0], [0, 1 / (0.1) ** 2]])
    R = np.array([[1 / (0.5) ** 2]])
    K, Nbar = simular_lqr(ss_sys, Q, R, ref=300.0, t_max=5.0)

if __name__ == "__main__":
    main()