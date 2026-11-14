from sqlalchemy.orm import Session
from app.checks.registry import registry
from app.services.finding_generator import generate_findings
from app.services.result_generator import generate_assessment_results

def run_checks(configuration:dict,platform=None)->list:
    checks=registry.get_checks(platform)
    results=[]
    for check in checks:
        results.extend(check.execute(configuration))
    return results
def run_assessment(db:Session,configuration:dict,tenant_id:str,assessment_id:str,platform=None):
    try:
        results=run_checks(configuration,platform)
        saved_results=generate_assessment_results(db,results,tenant_id,assessment_id)
        findings=generate_findings(db,results,tenant_id,assessment_id)
        db.commit()
        return {"results":results,"results_saved":len(saved_results),"findings_created":len(findings)}
    except Exception:
        db.rollback()
        raise
