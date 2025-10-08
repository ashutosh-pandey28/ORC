from django.urls import path
from .views import ORCAnalysisView,dashboard_view , export_excel, export_pdf_with_plots

urlpatterns = [
    path('api/analyze/', ORCAnalysisView.as_view(), name='analyze_orc'),
    path('', dashboard_view, name='dashboard'),
    path('export/excel/<int:run_id>/', export_excel, name='export_excel'),
    # path('export/pdf/<int:run_id>/', export_pdf, name='export_pdf'),
    path('export/pdf/', export_pdf_with_plots, name='export_pdf_with_plots'),

]