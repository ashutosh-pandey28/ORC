import io
from django.http import HttpResponse
from .models import ORCAnalysisRun, TimeSeriesData
import pandas as pd
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from PIL import Image
import base64
def generate_excel_report(run_id):
    """Generates an Excel file for a given run."""
    run = ORCAnalysisRun.objects.get(pk=run_id)
    # This is a placeholder for getting full data; in a real app you would save
    # the processed_df data to the database. For now, we'll just export the summary.
    
    summary_data = {
        "Run Name": [run.run_name],
        "Working Fluid": [run.working_fluid],
        "Avg. Thermal Efficiency (%)": [run.avg_thermal_efficiency * 100],
        "Avg. Net Work Output (kW)": [run.avg_net_work_output],
        "Carnot Efficiency (%)": [run.carnot_efficiency * 100]
    }
    df = pd.DataFrame(summary_data)
    
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Summary')
    output.seek(0)
    
    response = HttpResponse(
        output,
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="orc_report_{run.id}.xlsx"'
    return response

def generate_pdf_report(run_id,images_data=None):
    """Generates a simple PDF report for a given run."""
    run = ORCAnalysisRun.objects.get(pk=run_id)
    
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    p.setFont("Helvetica-Bold", 16)
    p.drawString(inch, height - inch, "ORC Performance Analysis Report")
    
    p.setFont("Helvetica", 12)
    p.drawString(inch, height - 1.5*inch, f"Run Name: {run.run_name}")
    p.drawString(inch, height - 1.7*inch, f"Working Fluid: {run.working_fluid}")
    p.drawString(inch, height - 2.1*inch, f"Average Thermal Efficiency: {(run.avg_thermal_efficiency * 100):.2f}%")
    p.drawString(inch, height - 2.3*inch, f"Average Net Work Output: {run.avg_net_work_output:.2f} kW")
    p.drawString(inch, height - 2.5*inch, f"Carnot Efficiency: {(run.carnot_efficiency * 100):.2f}%")

    if images_data:
        for title, image_b64 in images_data.items():
            p.showPage() # Create a new page for each plot
            p.setFont("Helvetica-Bold", 14)
            p.drawString(inch, height - inch, title)
            
            # Decode the Base64 string
            image_data = base64.b64decode(image_b64.split(',')[1])
            image = Image.open(io.BytesIO(image_data))
            
            # Draw the image on the PDF, scaling to fit
            p.drawInlineImage(image, inch, height - 6*inch, width=6*inch, height=4.5*inch, preserveAspectRatio=True)

    

    p.showPage()
    p.save()
    
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="orc_report_{run.id}.pdf"'
    return response