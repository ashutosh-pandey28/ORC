import pandas as pd
from CoolProp.CoolProp import PropsSI
import numpy as np

def calculate_orc_performance(df, fluid='R245fa'):
    """
    Performs thermodynamic calculations and adds the results as new columns
    to the input DataFrame.
    """
    # ... (Keep the existing calculation logic inside the loop) ...
    # ... but instead of appending to a new list of dicts, append to simple lists.

    efficiencies = []
    work_outputs = []
    
    # Convert pressures from kPa to Pa
    df['P_evaporator_Pa'] = df['P_evaporator'] * 1000
    df['P_condenser_Pa'] = df['P_condenser'] * 1000

    for index, row in df.iterrows():
        try:
            # --- Your existing calculation logic from the loop goes here ---
            T_evap_K = row['T_evaporator'] + 273.15
            T_cond_K = row['T_condenser'] + 273.15
            P_evap_Pa = row['P_evaporator_Pa']
            P_cond_Pa = row['P_condenser_Pa']
            m_dot = row['mass_flow_rate']

            h2 = PropsSI('H', 'P', P_evap_Pa, 'Q', 1, fluid)
            s2 = PropsSI('S', 'P', P_evap_Pa, 'Q', 1, fluid)
            h4 = PropsSI('H', 'P', P_cond_Pa, 'Q', 0, fluid)
            h1 = h4
            h3 = PropsSI('H', 'P', P_cond_Pa, 'S', s2, fluid)

            q_in = m_dot * (h2 - h1)
            w_turbine = m_dot * (h2 - h3)
            w_net = w_turbine
            
            thermal_efficiency = (w_net / q_in) if q_in > 0 else 0
            
            efficiencies.append(thermal_efficiency)
            work_outputs.append(w_net / 1000) # in kW
        except ValueError:
            efficiencies.append(None) # Append None on failure
            work_outputs.append(None)

    # Add the new data as columns to the original DataFrame
    df['thermal_efficiency'] = efficiencies
    df['net_work_output'] = work_outputs
    
    return df # Return the entire DataFrame with the new columns


def get_ts_diagram_data(df, fluid='R245fa'):
    """Calculates data for the T-s diagram including saturation dome and cycle path."""
    T_crit = PropsSI('Tcrit', fluid) - 0.1 # Critical Temperature
    T_min = PropsSI('Tmin', fluid) + 1.0

    # Saturation Dome
    temps = np.linspace(T_min, T_crit, 100)
    s_liquid = [PropsSI('S', 'T', T, 'Q', 0, fluid) for T in temps]
    s_vapor = [PropsSI('S', 'T', T, 'Q', 1, fluid) for T in temps]
    
    # Average Cycle State Points
    P_evap_avg = df['P_evaporator_Pa'].mean()
    P_cond_avg = df['P_condenser_Pa'].mean()

    # State 4 -> 1 -> 2 (Liquid heating and evaporation)
    T4 = PropsSI('T', 'P', P_cond_avg, 'Q', 0, fluid)
    s4 = PropsSI('S', 'P', P_cond_avg, 'Q', 0, fluid)
    
    T2 = PropsSI('T', 'P', P_evap_avg, 'Q', 1, fluid)
    s2 = PropsSI('S', 'P', P_evap_avg, 'Q', 1, fluid)
    
    # State 2 -> 3 (Turbine expansion)
    s3 = s2 # Ideal expansion
    T3 = PropsSI('T', 'P', P_cond_avg, 'S', s3, fluid)
    
    cycle_s = [s4, s2, s3, s4] # We approximate state 1 as s4 for plotting
    cycle_T = [T4, T2, T3, T4]

    return {
        "temps": (temps - 273.15).tolist(), # Convert to Celsius
        "s_liquid": s_liquid,
        "s_vapor": s_vapor,
        "cycle_s": cycle_s,
        "cycle_T": (np.array(cycle_T) - 273.15).tolist(), # Convert to Celsius
    }