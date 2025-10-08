import pandas as pd
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import render
from .models import ORCAnalysisRun
from django.http import HttpResponse
from .thermo_calculator import calculate_orc_performance, get_ts_diagram_data
from .ml_optimizer import ORCOptimizer
from .exports import generate_excel_report, generate_pdf_report
import json

def dashboard_view(request):
    """Renders the main dashboard page."""
    return render(request, 'analysis/dashboard.html')

class ORCAnalysisView(APIView):
    """
    Handles the CSV file upload, performs all analyses, and returns the results.
    """
    def post(self, request, *args, **kwargs):
        csv_file = request.FILES.get('csv_file')
        run_name = request.data.get('run_name', 'Unnamed Run')
        working_fluid = request.data.get('working_fluid', 'R245fa')

        if not csv_file:
            return Response({"error": "No CSV file provided"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            df = pd.read_csv(csv_file)
            required_cols = {'timestamp', 'T_evaporator', 'T_condenser', 'P_evaporator', 'P_condenser', 'mass_flow_rate'}
            if not required_cols.issubset(df.columns):
                 return Response({"error": f"Missing required columns. Needed: {required_cols}"}, status=status.HTTP_400_BAD_REQUEST)
            
            df['timestamp'] = pd.to_datetime(df['timestamp'])

            # 1. Perform core thermodynamic calculations
            processed_df = calculate_orc_performance(df.copy(), working_fluid)
            processed_df.dropna(inplace=True)

            # --- Start New Feature Integrations ---
            optimization_results = None
            ts_data = None
            
            if not processed_df.empty:
                # 2. Run the Machine Learning Optimizer
                optimizer = ORCOptimizer()
                optimizer.train(processed_df)
                optimization_results = optimizer.find_optimal_conditions(processed_df)
                
                # 3. Get T-s Diagram Data
                ts_data = get_ts_diagram_data(processed_df, working_fluid)
            # --- End New Feature Integrations ---

            # Calculate summary stats
            avg_efficiency = processed_df['thermal_efficiency'].mean()
            avg_work_output = processed_df['net_work_output'].mean()

            T_H = processed_df['T_evaporator'].mean() + 273.15
            T_L = processed_df['T_condenser'].mean() + 273.15
            carnot_efficiency = (1 - T_L / T_H) if T_H > 0 else 0

            # Create the database object for this run
            run = ORCAnalysisRun.objects.create(
                run_name=run_name,
                working_fluid=working_fluid,
                avg_thermal_efficiency=avg_efficiency,
                avg_net_work_output=avg_work_output,
                carnot_efficiency=carnot_efficiency
            )

            # Assemble the complete JSON response
            response_data = {
                'run_id': run.id,
                'run_name': run.run_name,
                'summary': {
                    'avg_thermal_efficiency': avg_efficiency,
                    'avg_net_work_output': avg_work_output,
                    'carnot_efficiency': carnot_efficiency,
                },
                'optimization': optimization_results,
                'plots': {
                    'ts_diagram_data': ts_data,
                    'efficiency_vs_T_evap': {
                        'x_data': processed_df['T_evaporator'].tolist(),
                        'y_data': processed_df['thermal_efficiency'].tolist(),
                    },
                    'efficiency_vs_P_cond': {
                        'x_data': processed_df['P_condenser'].tolist(),
                        'y_data': processed_df['thermal_efficiency'].tolist(),
                    },
                    'efficiency_vs_mass_flow': {
                        'x_data': processed_df['mass_flow_rate'].tolist(),
                        'y_data': processed_df['thermal_efficiency'].tolist(),
                    }
                }
            }
            return Response(response_data, status=status.HTTP_200_OK)

        except Exception as e:
            # Provide a more informative error message
            return Response({"error": f"An unexpected error occurred: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# --- New Views for File Exports ---

def export_excel(request, run_id):
    """Triggers the Excel report generation and download."""
    try:
        return generate_excel_report(run_id)
    except ORCAnalysisRun.DoesNotExist:
        return HttpResponse("Analysis run not found.", status=404)

def export_pdf_with_plots(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            run_id = data.get('run_id')
            images_data = data.get('images', {})
            return generate_pdf_report(run_id, images_data)
        except Exception as e:
            return HttpResponse(f"Error generating PDF: {e}", status=500)
    return HttpResponse("This endpoint only accepts POST requests.", status=405)