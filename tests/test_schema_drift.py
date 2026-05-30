from monitoring_system.core.models import ColumnContract, DataContract, PipelineMetadata
from monitoring_system.detectors.schema_drift import SchemaDriftDetector


def test_schema_drift_detects_missing_and_new_columns():
    contract = DataContract(
        contract_id="c1",
        dataset="customers",
        pipeline="p1",
        owner="team",
        version="1",
        source={},
        schema=[ColumnContract("id", "string", required=True), ColumnContract("name", "string", required=True)],
        quality_rules={},
        freshness={},
        drift_rules={},
        alerting={},
    )
    metadata = PipelineMetadata("p1", "customers", "local", {"id": "string", "full_name": "string"}, 1)
    findings = SchemaDriftDetector().detect(contract, metadata)
    checks = {finding.check for finding in findings}
    assert "schema.missing_column" in checks
    assert "schema.new_column" in checks

