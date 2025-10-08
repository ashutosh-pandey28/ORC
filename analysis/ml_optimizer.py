import numpy as np
from sklearn.ensemble import RandomForestRegressor
from scipy.optimize import minimize

class ORCOptimizer:
    """
    A class to train a machine learning model on ORC data and find
    optimal operating conditions for maximizing thermal efficiency.
    """
    def __init__(self):
        # We use RandomForest as it's robust and handles non-linear relationships well.
        self.model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
        self.is_trained = False
        # Define the features the model will be trained on.
        self.feature_names = ['T_evaporator', 'P_evaporator', 'T_condenser', 'P_condenser', 'mass_flow_rate']

    def train(self, df):
        """Trains the model on the provided experimental DataFrame."""
        if df.empty or 'thermal_efficiency' not in df.columns:
            print("Warning: DataFrame is empty or missing 'thermal_efficiency'. ML model not trained.")
            return

        X = df[self.feature_names]
        y = df['thermal_efficiency']
        
        self.model.fit(X, y)
        self.is_trained = True

    def find_optimal_conditions(self, df):
        """
        Uses the trained model to find the optimal T_evaporator and P_evaporator
        that maximize thermal efficiency, keeping other conditions at their average.
        """
        if not self.is_trained:
            return None

        # We'll optimize the two most influential variables: T_evap and P_evap.
        # Other variables are held constant at their average value from the experiment.
        avg_T_cond = df['T_condenser'].mean()
        avg_P_cond = df['P_condenser'].mean()
        avg_mass_flow = df['mass_flow_rate'].mean()

        # The objective function to minimize (which is negative efficiency).
        def objective_function(x):
            T_evap, P_evap = x
            input_features = np.array([[T_evap, P_evap, avg_T_cond, avg_P_cond, avg_mass_flow]])
            # We return the negative of the prediction because SciPy performs minimization.
            return -self.model.predict(input_features)[0]

        # Define reasonable bounds for the search based on the data's min/max values.
        bounds = [
            (df['T_evaporator'].min(), df['T_evaporator'].max()),
            (df['P_evaporator'].min(), df['P_evaporator'].max())
        ]
        
        # The initial guess is the average values from the data.
        initial_guess = [df['T_evaporator'].mean(), df['P_evaporator'].mean()]

        result = minimize(objective_function, initial_guess, bounds=bounds, method='L-BFGS-B')

        if result.success:
            optimal_T, optimal_P = result.x
            max_efficiency = -result.fun
            return {
                "optimal_T_evaporator": optimal_T,
                "optimal_P_evaporator": optimal_P,
                "predicted_max_efficiency": max_efficiency
            }
            
        return None