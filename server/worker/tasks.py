# In worker/tasks.py
from .celery_app import celery_app
from app.db import database  # Our MongoDB access layer
from app.services.algorithm.JobShopScheduler import JobShopScheduler
from app.services.s3_service import upload_image_to_s3
# from app.services.plotting_service import create_schedule_plot, create_fitness_plot
import numpy as np

@celery_app.task
def run_genetic_algorithm(run_id: str):
    # 1. Fetch the run parameters from MongoDB
    run_doc = database.runs.find_one({"_id": run_id})
    params = run_doc['parameters']
    
    # 2. Update status to RUNNING
    database.runs.update_one({"_id": run_id}, {"$set": {"status": "RUNNING"}})

    try:
        # 3. Instantiate and run the scheduler (your existing logic)
        scheduler = JobShopScheduler(
            m=params['m'], n=params['n'], a=params['a'], N=params['N'], 
            Pc=params['Pc'], Pm=params['Pm'], T=params['T'],
            machine_data=params['machine_data'],
            ptime_data=params['ptime_data']
        )
        scheduler.set_distance_matrix(np.array(params['distance_matrix']))
        scheduler.stagnation_limit = params['stagnation_limit']
        
        best_chromosome = JobShopScheduler.GeneticAlgorithm(scheduler)

        # 4. Generate visualization images (NEW STEP)
        # schedule_image_bytes = create_schedule_plot(best_chromosome)
        # fitness_image_bytes = create_fitness_plot(scheduler.fitness_history) # Assuming scheduler tracks this

        # 5. Upload images to S3 (NEW STEP)
        schedule_url = upload_image_to_s3(schedule_image_bytes, f"{run_id}_schedule.png")
        fitness_url = upload_image_to_s3(fitness_image_bytes, f"{run_id}_fitness.png")

        # 6. Serialize results (using a Pydantic model based on your chromosome_to_dict)
        result_data = { ... } # Based on your function

        # 7. Update the final document in MongoDB
        database.runs.update_one({"_id": run_id}, {"$set": {
            "status": "COMPLETED",
            "results": {
                "data": result_data,
                "schedule_image_url": schedule_url,
                "fitness_chart_image_url": fitness_url,
            }
        }})
    except Exception as e:
        # Handle any failure during the GA run
        database.runs.update_one({"_id": run_id}, {"$set": {"status": "FAILED", "error_message": str(e)}})