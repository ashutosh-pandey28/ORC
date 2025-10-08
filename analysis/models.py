from django.db import models

class ORCAnalysisRun(models.Model):
    """Stores metadata and summary results for each uploaded CSV."""
    run_name = models.CharField(max_length=100)
    upload_timestamp = models.DateTimeField(auto_now_add=True)
    working_fluid = models.CharField(max_length=50, default='R245fa')
    
    # Summary results
    avg_thermal_efficiency = models.FloatField(null=True, blank=True)
    avg_net_work_output = models.FloatField(null=True, blank=True)
    carnot_efficiency = models.FloatField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.run_name} ({self.id})"

class TimeSeriesData(models.Model):
    """Stores the raw time-series data from the CSV, linked to an analysis run."""
    run = models.ForeignKey(ORCAnalysisRun, related_name='timeseries_data', on_delete=models.CASCADE)
    timestamp = models.DateTimeField()
    T_evaporator = models.FloatField()
    T_condenser = models.FloatField()
    P_evaporator = models.FloatField()
    P_condenser = models.FloatField()
    mass_flow_rate = models.FloatField()
    
    # Calculated fields per time step
    thermal_efficiency = models.FloatField(null=True)
    net_work_output = models.FloatField(null=True)