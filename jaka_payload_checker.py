
import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="JAKA Zu-20 Payload Checker", layout="centered")

st.title("JAKA Zu-20 — Payload & Offset Checker")
st.markdown("""
**Instruções:** insira a massa da caixa e da garra (kg) e a distância do centro de massa até o centro da flange (mm). 
O app compara a massa total com a capacidade aproximada do robô Zu-20 em função do offset (curva aproximada do manual JAKA). 
**Observação:** curva aproximada a partir do manual técnico JAKA Zu Series. Para aplicações críticas confirme com o fornecedor.
""")

# Inputs
col1, col2 = st.columns(2)
with col1:
    box_mass = st.number_input("Massa da caixa (kg)", min_value=0.0, value=1.0, step=0.1, format="%.3f")
    com_offset = st.number_input("Offset do centro de massa (mm) — distância radial do flange", min_value=0.0, value=200.0, step=1.0, format="%.1f")
with col2:
    gripper_mass = st.number_input("Massa da garra/efetuador (kg)", min_value=0.0, value=2.0, step=0.1, format="%.3f")
    safety_factor = st.number_input("Fator de segurança (ex.: 1.2 = 20% extra)", min_value=1.0, value=1.2, step=0.05, format="%.2f")

total_mass = box_mass + gripper_mass
st.markdown(f"**Massa total no TCP:** {total_mass:.3f} kg (caixa {box_mass:.3f} kg + garra {gripper_mass:.3f} kg)")

# --- Payload curve (piecewise-linear approximation) ---
# Points (offset_mm, payload_kg) digitized/approximated from JAKA Zu series hardware manual (payload offset plot).
points = np.array([
    [0,   20.0],
    [100, 20.0],
    [200, 15.0],
    [300, 10.0],
    [400, 5.0],
    [500, 0.0],
    [600, 0.0]
])

offsets = points[:,0]
payloads = points[:,1]

def allowed_payload_at(offset_mm):
    # If offset beyond the last point, allowed = 0
    if offset_mm <= offsets[0]:
        return payloads[0]
    if offset_mm >= offsets[-1]:
        return payloads[-1]
    # linear interpolation
    return float(np.interp(offset_mm, offsets, payloads))

allowed_raw = allowed_payload_at(com_offset)
allowed_with_sf = allowed_raw / safety_factor  # required allowed mass must be <= allowed_with_sf

approved = (total_mass <= allowed_with_sf)

st.markdown("### Resultado da verificação")
if approved:
    margin = allowed_with_sf - total_mass
    st.success(f"APROVADO ✅ — Massa permitida (com fator de segurança): {allowed_with_sf:.3f} kg. Margem restante: {margin:.3f} kg.")
else:
    deficit = total_mass - allowed_with_sf
    st.error(f"NÃO APROVADO ❌ — Massa permitida (com fator de segurança): {allowed_with_sf:.3f} kg. Você ultrapassa em {deficit:.3f} kg.")

# Show numeric details and suggestion
st.write("**Detalhes:**")
st.write(f"- Capacidade nominal do robô (offset {com_offset:.1f} mm): {allowed_raw:.3f} kg")
st.write(f"- Capacidade considerada após fator de segurança ({safety_factor:.2f}): {allowed_with_sf:.3f} kg")
st.write("- Observação: esta verificação **não** inclui cálculo de momento (torque) nem análise de inércia dos eixos. Para cargas deslocadas angularmente ou aplicações dinâmicas, recomenda-se análise completa de momentos e consulta ao fabricante.")

# Plot
fig, ax = plt.subplots(figsize=(6,4))
ax.plot(offsets, payloads, marker='o', label='Curva aproximada (manual JAKA)')
ax.axvline(com_offset, color='gray', linestyle='--', linewidth=0.8)
ax.scatter([com_offset],[allowed_raw], color='red', zorder=5, label=f'Offset = {com_offset:.1f} mm\nCapacidade = {allowed_raw:.2f} kg')
ax.scatter([com_offset],[total_mass], color='green' if approved else 'red', zorder=6, label=f'Massa total = {total_mass:.2f} kg')
ax.set_xlabel('Offset do CG (mm)')
ax.set_ylabel('Payload máximo (kg)')
ax.set_title('JAKA Zu-20 — Payload vs Offset (aprox.)')
ax.set_xlim(0, max(600, com_offset*1.1))
ax.set_ylim(0, max(25, allowed_raw*1.2, total_mass*1.2))
ax.grid(True, which='both', linestyle='--', linewidth=0.5)
ax.legend(loc='best')
st.pyplot(fig)

st.markdown("---")
st.markdown("**Fontes:** JAKA Zu Series Hardware User Manual — seção 'Zu 20 payload offset'. (Curva aproximada digitalizada para verificação preliminar).")
st.markdown("**Aviso:** Para projetos finais e homologação, confirme com a JAKA e realize testes físicos.")

st.markdown("Se quiser, posso gerar um relatório CSV com os valores ou adicionar verificação de momento (Nm) com base na distância e nos dados de torque por eixo — deseja que eu inclua isso?")
