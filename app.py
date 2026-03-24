import streamlit as st
import numpy as np
from scipy.integrate import odeint
import plotly.graph_objects as go

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="In-Silico Bioreactor: Microbial Kinetics Simulator", 
    layout="wide"
)

# --- SIDEBAR: INPUT CONTROLS ---
st.sidebar.title("Simulation Parameters")
st.sidebar.markdown("Adjust the biological and environmental parameters below:")

sim_time = st.sidebar.slider("Simulation Time (hours)", min_value=0, max_value=100, value=50, step=1)
X0 = st.sidebar.slider(r"Initial Biomass ($X_0$) [g/L]", min_value=0.01, max_value=1.0, value=0.05, step=0.01)
S0 = st.sidebar.slider(r"Initial Substrate ($S_0$) [g/L]", min_value=1.0, max_value=100.0, value=10.0, step=0.1)
mu_max = st.sidebar.slider(r"Max Specific Growth Rate ($\mu_{max}$) [1/hr]", min_value=0.05, max_value=1.0, value=0.20, step=0.01)
Ks = st.sidebar.slider(r"Monod Constant ($K_s$) [g/L]", min_value=0.1, max_value=10.0, value=0.5, step=0.1)
Yxs = st.sidebar.slider(r"Yield Coefficient ($Y_{x/s}$) [g/g]", min_value=0.1, max_value=1.0, value=0.5, step=0.05)
alpha = st.sidebar.slider(r"Growth-assoc Product Const ($\alpha$)", min_value=0.0, max_value=1.0, value=0.5, step=0.05)
beta = st.sidebar.slider(r"Non-growth-assoc Product Const ($\beta$)", min_value=0.0, max_value=0.5, value=0.1, step=0.01)

# --- MATHEMATICAL ENGINE ---
def bioreactor_model(y, t, mu_max, Ks, Yxs, alpha, beta):
    """
    System of Ordinary Differential Equations (ODEs) for microbial growth, 
    substrate consumption, and product formation.
    
    y[0] = Biomass (X)
    y[1] = Substrate (S)
    y[2] = Product (P)
    """
    X, S, P = y
    
    # Monod Equation for specific growth rate 
    # (Checking if S > 0 to naturally prevent anomalous negative growth mechanics)
    mu = mu_max * (S / (Ks + S)) if S > 0 else 0.0
    
    # Differential equations
    dXdt = mu * X
    
    # Handle potential edge cases strictly (e.g., division by zero if Yield is ever somehow set to 0)
    if Yxs > 0:
        dSdt = -(1.0 / Yxs) * mu * X
    else:
        dSdt = 0.0
        
    # Luedeking-Piret model for product formation
    dPdt = alpha * mu * X + beta * X
    
    # Stop changes if substrate is depleted perfectly to 0 or below 
    if S <= 0 and dSdt < 0:
        dSdt = 0.0
        
    return [dXdt, dSdt, dPdt]

# Initial conditions (assuming starting product P0 = 0)
y0 = [X0, S0, 0.0]

# Generate time vector to solve across (high resolution for smooth charts)
t = np.linspace(0, sim_time, num=max(10, sim_time * 10 + 1))

# Solve ODEs using scipy.integrate.odeint
solution = odeint(bioreactor_model, y0, t, args=(mu_max, Ks, Yxs, alpha, beta))

# Extract time-series data
X_out = solution[:, 0]
S_out = solution[:, 1]
P_out = solution[:, 2]

# --- MAIN PANEL: LAYOUT & TEXT ---
st.title("In-Silico Bioreactor: Microbial Kinetics Simulator")
st.markdown("""
This application uses **Monod kinetics** to simulate microbial growth in a dynamic batch bioreactor. 
- **Biomass** growth is modeled using the Monod equation, demonstrating characteristic lag, exponential, stationary, and death phases.
- **Substrate** is consumed proportionally to biomass production, restricted by the cellular yield coefficient.
- **Product** formation follows the Luedeking-Piret model, accounting for both growth-associated and non-growth-associated product generation.
""")

# --- DYNAMIC VISUALIZATION ---
# Add a toggle for visualization mode
viz_mode = st.radio(
    "Select Visualization Mode",
    options=["2D Kinetic Graph", "3D Phase Space Trajectory"],
    horizontal=True
)

if viz_mode == "2D Kinetic Graph":
    fig = go.Figure()

    # Add respective lines for Biomass, Substrate, and Product
    fig.add_trace(go.Scatter(x=t, y=X_out, mode='lines', name='Biomass (X)', line=dict(color='green', width=3)))
    fig.add_trace(go.Scatter(x=t, y=S_out, mode='lines', name='Substrate (S)', line=dict(color='red', width=3)))
    fig.add_trace(go.Scatter(x=t, y=P_out, mode='lines', name='Product (P)', line=dict(color='blue', width=3)))

    # Format visual layout
    fig.update_layout(
        xaxis_title="Time (hours)",
        yaxis_title="Concentration (g/L)",
        height=550,
        hovermode="x unified",  # Creates a nice unified crosshair tooltip
        legend=dict(yanchor="top", y=0.98, xanchor="right", x=0.98),
        margin=dict(l=0, r=0, t=30, b=0)
    )
else:
    # 3D Phase Space Trajectory
    fig = go.Figure(data=[go.Scatter3d(
        x=S_out,
        y=X_out,
        z=P_out,
        mode='lines+markers',
        marker=dict(
            size=4,
            color=t,                # set color to time array
            colorscale='Viridis',  # visually striking continuous colorscale
            opacity=0.8,
            colorbar=dict(title="Time (hrs)")
        ),
        line=dict(
            color=t,
            colorscale='Viridis',
            width=4
        )
    )])
    
    # Format 3D layout
    fig.update_layout(
        height=650,
        scene=dict(
            xaxis_title='Substrate (S) [g/L]',
            yaxis_title='Biomass (X) [g/L]',
            zaxis_title='Product (P) [g/L]',
            aspectmode='cube' # ensure custom aspect ratio so the 3D box doesn't look squished
        ),
        margin=dict(l=0, r=0, t=30, b=0)
    )

# Render Plotly chart in Streamlit
st.plotly_chart(fig, use_container_width=True)

# --- KPIs AND METRICS ---
st.markdown("### Key Performance Indicators (KPIs)")

# 1. Max Biomass Achieved
max_biomass = np.max(X_out)

# 2. Final Product Concentration
final_product = P_out[-1]

# 3. Substrate Depletion Time
depletion_indices = np.where(S_out < 0.1)[0]
if len(depletion_indices) > 0:
    deplete_time = t[depletion_indices[0]]
    deplete_str = f"{deplete_time:.1f} hrs"
else:
    deplete_str = "Not completely depleted"

# Create three columns for metrics
col1, col2, col3 = st.columns(3)
col1.metric(label="Maximum Biomass Achieved", value=f"{max_biomass:.2f} g/L")
col2.metric(label="Final Product Concentration", value=f"{final_product:.2f} g/L")
col3.metric(label="Substrate Depletion (< 0.1 g/L)", value=deplete_str)

st.markdown("---")
st.markdown("💡 *Try dragging the sliders in the sidebar to dynamically observe how environmental conditions shift the onset and duration of different growth phases.*")
